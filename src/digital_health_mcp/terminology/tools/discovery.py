"""Discovery tools: browse what OCL publishes, and suggest standard codes
for a free-text term across any configured code system.

``terminology_browse`` is OCL-specific (organizations, sources and
collections are OCL concepts); it also lists the external code systems the
registry routes elsewhere, so the model sees the whole terminology estate.
"""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from ..client import get_client, require_safe_segment
from ..exceptions import OCLError
from ..models import (
    summarize_collection,
    summarize_concept,
    summarize_org,
    summarize_source,
)
from ..registry import get_registry
from ._util import as_json, backend_error, confidence_band, error_text, similarity

_KINDS = {
    "organizations": ("orgs", summarize_org),
    "sources": ("sources", summarize_source),
    "collections": ("collections", summarize_collection),
}


async def _browse(kind: str, owner: str, item_id: str, query: str,
                  expand: bool, limit: int) -> dict[str, Any]:
    segment, summarise = _KINDS[kind]
    client = get_client()
    if kind == "organizations" and (item_id or owner):
        org = require_safe_segment(item_id or owner, "id")
        raw = await client.get(f"/orgs/{org}/")
        detail = summarize_org(raw)
        for key in ("sources_url", "collections_url", "public_sources",
                    "public_collections", "company"):
            detail[key] = raw.get(key)
        return detail
    if item_id:
        require_safe_segment(owner, "owner")
        require_safe_segment(item_id, "id")
        base = f"/orgs/{owner}/{segment}/{item_id}/"
        if kind == "collections" and expand:
            concepts, meta = await client.paginate(f"{base}concepts/", max_records=limit)
            return {"collection": item_id, "total_concepts": meta.get("num_found"),
                    "returned": len(concepts),
                    "concepts": [summarize_concept(c) for c in concepts]}
        raw = await client.get(base, params={"verbose": "true"})
        detail = summarise(raw)
        if kind == "sources":
            for key in ("concepts_url", "mappings_url", "custom_validation_schema"):
                detail[key] = raw.get(key)
        return detail
    path = f"/orgs/{require_safe_segment(owner, 'owner')}/{segment}/" if owner else f"/{segment}/"
    params = {"q": query} if query else None
    items, meta = await client.paginate(path, params=params, max_records=limit)
    return {"query": query or None, "total_found": meta.get("num_found"),
            "returned": len(items), kind: [summarise(i) for i in items]}


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def terminology_browse(
        kind: str = "sources",
        owner: str = "",
        id: str = "",
        query: str = "",
        expand: bool = False,
        limit: int = 50,
    ) -> str:
        """Browse the OCL terminology catalogue: organizations, sources
        (code systems) and collections (value sets).

        - no ``id``: list items, optionally filtered by ``owner`` / ``query``;
        - with ``id`` (and ``owner`` for sources/collections): one item's
          details;
        - ``kind='collections'`` with ``id`` and ``expand=true``: the
          concepts the collection contains.

        Listing sources also shows the external code systems (e.g. SNOMED
        CT, ICD-11) that are answered by other configured servers.

        Args:
            kind: 'organizations', 'sources' or 'collections'.
            owner: owning organization id, e.g. 'IHIMS'.
            id: the organization, source or collection id, e.g. 'HMIS5.9'.
            query: free-text filter when listing, e.g. 'ICD', 'register'.
            expand: with a collection id, list its concepts.
            limit: maximum items to return.
        """
        if kind not in _KINDS:
            return as_json({"error": f"kind must be one of {sorted(_KINDS)}"})
        try:
            result = await _browse(kind, owner, id, query, expand, limit)
        except OCLError as exc:
            return error_text(exc)
        if kind == "sources" and not id:
            routes = get_registry().describe()["routes"]
            if routes:
                result["external_systems"] = routes
        return as_json(result)

    @mcp.tool()
    async def terminology_suggest(
        term: str,
        systems: list[str] | None = None,
        limit: int = 5,
        find_duplicates: bool = False,
        threshold: float = 0.85,
    ) -> str:
        """Suggest standard codes for a free-text clinical term, ranked by
        lexical similarity, as the first step of a reviewed mapping workflow.

        Confidence is a retrieval score, not a confirmed mapping: check the
        top candidate with terminology_lookup or terminology_compare before
        adopting it. With ``find_duplicates``, also report near-identical
        concepts within each system (candidate duplicates to clean up).

        Args:
            term: the text to code, e.g. 'high blood pressure'.
            systems: code systems to search; defaults to
                ['SNOMEDCT', 'ICD11']. Use [''] to search every OCL source.
            limit: candidates to return per system.
            find_duplicates: also return near-duplicate pairs per system.
            threshold: similarity cut-off for duplicates, 0-1.
        """
        registry = get_registry()
        targets = systems if systems is not None else ["SNOMEDCT", "ICD11"]
        out: dict[str, Any] = {"input_term": term, "suggestions": {}}
        for system in targets:
            backend, ref = registry.resolve(system)
            scan = max(limit, 50) if find_duplicates else limit
            try:
                found = await backend.search(ref, term, limit=scan)
            except OCLError as exc:
                out["suggestions"][ref.label] = {"error": backend_error(backend.name, exc)}
                continue
            concepts = found.get("concepts") or []
            ranked = sorted(
                ({**_brief(c), "confidence": similarity(term, c.get("display_name") or "")}
                 for c in concepts),
                key=lambda c: c["confidence"], reverse=True,
            )[:limit]
            for c in ranked:
                c["confidence_band"] = confidence_band(c["confidence"])
            entry: dict[str, Any] = {"server": backend.name, "candidates": ranked}
            if find_duplicates:
                entry["duplicates"] = _duplicates(concepts, threshold)
            out["suggestions"][ref.label] = entry
        out["explanation"] = (
            "Candidates retrieved by text search and ranked by lexical similarity "
            "to the input term. Verify the top hit's definition before use."
        )
        return as_json(out)


def _brief(concept: dict[str, Any]) -> dict[str, Any]:
    return {k: concept.get(k) for k in ("id", "display_name", "source", "system", "owner", "url")
            if concept.get(k) is not None}


def _duplicates(concepts: list[dict[str, Any]], threshold: float) -> list[dict[str, Any]]:
    pairs = []
    for i, a in enumerate(concepts):
        for b in concepts[i + 1:]:
            score = similarity(a.get("display_name") or "", b.get("display_name") or "")
            if score >= threshold:
                pairs.append({"confidence": score,
                              "a": {"id": a.get("id"), "display_name": a.get("display_name")},
                              "b": {"id": b.get("id"), "display_name": b.get("display_name")}})
    return sorted(pairs, key=lambda p: p["confidence"], reverse=True)
