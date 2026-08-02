"""AI-assisted semantic services.

These tools combine live OCL data with a deterministic lexical similarity score
to produce *evidence packages* the calling model can reason over. They do not
call an external LLM themselves -- the "AI reasoning" is performed by the MCP
client (Claude) using the structured evidence returned here. Every response
follows a consistent shape:

    matched concept, terminology, confidence score, relationship, explanation,
    supporting evidence

Confidence is a transparent 0-1 lexical score (difflib ratio over normalised
names, with a small bonus for exact code/synonym hits). It is a *retrieval*
signal, not a clinical judgement: the model should treat it as supporting
evidence and make the final semantic call.
"""

from __future__ import annotations

import difflib
from typing import Any

from mcp.server.fastmcp import FastMCP

from ..client import OCLClient, get_client, require_safe_segment
from ..exceptions import OCLError
from ._util import as_json, error_text, owner_kind


def _normalise(text: str) -> str:
    return " ".join((text or "").lower().split())


def _similarity(a: str, b: str) -> float:
    """Lexical similarity in [0, 1] between two names."""
    na, nb = _normalise(a), _normalise(b)
    if not na or not nb:
        return 0.0
    if na == nb:
        return 1.0
    base = difflib.SequenceMatcher(None, na, nb).ratio()
    # Token-overlap bonus so "high blood pressure" ~ "blood pressure high".
    ta, tb = set(na.split()), set(nb.split())
    overlap = len(ta & tb) / len(ta | tb) if (ta | tb) else 0.0
    return round(max(base, 0.5 * base + 0.5 * overlap), 3)


def _confidence_band(score: float) -> str:
    if score >= 0.9:
        return "high"
    if score >= 0.7:
        return "moderate"
    if score >= 0.5:
        return "low"
    return "very low"


async def _search_concepts(
    client: OCLClient, query: str, source: str, limit: int
) -> list[dict[str, Any]]:
    params: dict[str, Any] = {"q": query, "verbose": "false"}
    if source:
        # Global search then filter by source (owner-agnostic).
        items, _ = await client.paginate("/concepts/", params=params, max_records=limit * 4)
        return [c for c in items if (c.get("source") or "").upper() == source.upper()][:limit]
    items, _ = await client.paginate("/concepts/", params=params, max_records=limit)
    return items


def _rank(term: str, concepts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    scored = []
    for c in concepts:
        score = _similarity(term, c.get("display_name") or "")
        scored.append(
            {
                "id": c.get("id"),
                "display_name": c.get("display_name"),
                "source": c.get("source"),
                "owner": c.get("owner"),
                "url": c.get("url"),
                "confidence": score,
                "confidence_band": _confidence_band(score),
            }
        )
    scored.sort(key=lambda x: x["confidence"], reverse=True)
    return scored


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def suggest_mapping(
        term: str, to_source: str = "", limit: int = 5
    ) -> str:
        """Suggest candidate concepts a free-text term could map to.

        Searches OCL for the term and ranks results by lexical similarity,
        returning an evidence package for each candidate. Intended as the first
        step of a human/AI-in-the-loop mapping workflow.

        Args:
            term: the text to map, e.g. 'high blood pressure'.
            to_source: optional target terminology to restrict candidates to
                (e.g. 'SNOMEDCT', 'ICD11').
            limit: number of candidates to return.
        """
        try:
            concepts = await _search_concepts(get_client(), term, to_source, limit)
        except OCLError as exc:
            return error_text(exc)
        ranked = _rank(term, concepts)
        return as_json(
            {
                "input_term": term,
                "target_terminology": to_source or "any",
                "candidate_count": len(ranked),
                "candidates": ranked,
                "relationship": "candidate (SAME-AS if confirmed)",
                "explanation": (
                    "Candidates were retrieved from OCL by text search and "
                    "ranked by lexical similarity to the input term. Confidence "
                    "is a retrieval score, not a confirmed mapping -- review the "
                    "top candidate's definition before adopting it."
                ),
                "supporting_evidence": "OCL /concepts/ text search",
            }
        )

    @mcp.tool()
    async def suggest_standard_code(
        term: str,
        standards: list[str] | None = None,
        limit: int = 3,
    ) -> str:
        """Suggest standard codes (SNOMED CT / ICD-11) for a clinical term.

        A convenience wrapper over ``suggest_mapping`` that queries the common
        international standards on Nepal OCL and returns the best candidate per
        standard.

        Args:
            term: the clinical term, e.g. 'hypertension'.
            standards: source short codes to try; defaults to
                ['SNOMEDCT', 'ICD11'].
            limit: candidates to return per standard.
        """
        targets = standards or ["SNOMEDCT", "ICD11"]
        client = get_client()
        out: dict[str, Any] = {"input_term": term, "suggestions": {}}
        for std in targets:
            try:
                concepts = await _search_concepts(client, term, std, limit)
                out["suggestions"][std] = _rank(term, concepts)
            except OCLError as exc:
                out["suggestions"][std] = {"error": error_text(exc)}
        out["explanation"] = (
            "Best-matching codes per standard, ranked by lexical similarity. "
            "Verify the top hit against the concept definition before use."
        )
        return as_json(out)

    @mcp.tool()
    async def semantic_similarity(
        owner_a: str,
        source_a: str,
        code_a: str,
        owner_b: str,
        source_b: str,
        code_b: str,
        owner_type: str = "Organization",
    ) -> str:
        """Score how similar two specific concepts are by name.

        Fetches both concepts and returns a lexical similarity score plus their
        names and any shared synonyms as supporting evidence.

        Args:
            owner_a/source_a/code_a: the first concept's coordinates.
            owner_b/source_b/code_b: the second concept's coordinates.
            owner_type: 'Organization' (default) or 'User' for both concepts.
        """
        for v, f in (
            (owner_a, "owner_a"), (source_a, "source_a"), (code_a, "code_a"),
            (owner_b, "owner_b"), (source_b, "source_b"), (code_b, "code_b"),
        ):
            require_safe_segment(v, f)
        kind = owner_kind(owner_type)
        client = get_client()
        try:
            ca = await client.get(f"/{kind}/{owner_a}/sources/{source_a}/concepts/{code_a}/")
            cb = await client.get(f"/{kind}/{owner_b}/sources/{source_b}/concepts/{code_b}/")
        except OCLError as exc:
            return error_text(exc)
        names_a = [n.get("name") for n in ca.get("names", []) or []]
        names_b = [n.get("name") for n in cb.get("names", []) or []]
        best = max(
            [_similarity(ca.get("display_name") or "", cb.get("display_name") or "")]
            + [_similarity(x, y) for x in names_a for y in names_b],
            default=0.0,
        )
        return as_json(
            {
                "concept_a": {
                    "source": source_a, "code": code_a,
                    "display_name": ca.get("display_name"), "names": names_a,
                },
                "concept_b": {
                    "source": source_b, "code": code_b,
                    "display_name": cb.get("display_name"), "names": names_b,
                },
                "confidence": best,
                "confidence_band": _confidence_band(best),
                "relationship": "SAME-AS" if best >= 0.9 else "related/uncertain",
                "explanation": (
                    "Best lexical similarity across the two concepts' preferred "
                    "names and synonyms."
                ),
                "supporting_evidence": {"names_a": names_a, "names_b": names_b},
            }
        )

    @mcp.tool()
    async def find_duplicate_concepts(
        owner: str,
        source: str,
        term: str,
        threshold: float = 0.85,
        limit: int = 50,
        owner_type: str = "Organization",
    ) -> str:
        """Find likely duplicate concepts for a term within one source.

        Searches the source for the term and returns groups of concepts whose
        names are near-identical (similarity >= ``threshold``) -- candidate
        duplicates worth de-duplicating.

        Args:
            owner: owning organization id.
            source: source short code to scan.
            term: the term to look for duplicates of, e.g. 'pregnancy'.
            threshold: similarity cut-off in [0, 1] (default 0.85).
            limit: maximum concepts to scan.
            owner_type: 'Organization' (default) or 'User'.
        """
        require_safe_segment(owner, "owner")
        require_safe_segment(source, "source")
        kind = owner_kind(owner_type)
        try:
            concepts, _ = await get_client().paginate(
                f"/{kind}/{owner}/sources/{source}/concepts/",
                params={"q": term, "verbose": "false"},
                max_records=limit,
            )
        except OCLError as exc:
            return error_text(exc)
        duplicates = []
        for i in range(len(concepts)):
            for j in range(i + 1, len(concepts)):
                a, b = concepts[i], concepts[j]
                score = _similarity(a.get("display_name") or "", b.get("display_name") or "")
                if score >= threshold:
                    duplicates.append(
                        {
                            "confidence": score,
                            "a": {"id": a.get("id"), "display_name": a.get("display_name")},
                            "b": {"id": b.get("id"), "display_name": b.get("display_name")},
                        }
                    )
        duplicates.sort(key=lambda x: x["confidence"], reverse=True)
        return as_json(
            {
                "source": source,
                "term": term,
                "threshold": threshold,
                "scanned": len(concepts),
                "duplicate_pairs": len(duplicates),
                "duplicates": duplicates,
                "explanation": (
                    "Pairs of concepts within the source whose names exceed the "
                    "similarity threshold; likely duplicates to review."
                ),
            }
        )

    @mcp.tool()
    async def explain_mapping(
        from_source: str, from_code: str, to_source: str, to_code: str
    ) -> str:
        """Assemble the evidence needed to explain a mapping.

        Gathers the actual OCL mapping (if any) plus both concepts' names, so
        the model can explain *why* the two codes are (or are not) equivalent.

        Args:
            from_source/from_code: the from-concept coordinates.
            to_source/to_code: the to-concept coordinates.
        """
        for v, f in (
            (from_source, "from_source"), (from_code, "from_code"),
            (to_source, "to_source"), (to_code, "to_code"),
        ):
            require_safe_segment(v, f)
        client = get_client()
        try:
            mappings, _ = await client.paginate(
                "/mappings/",
                params={
                    "fromConcept": from_code, "fromConceptSource": from_source,
                    "toConcept": to_code, "toConceptSource": to_source,
                },
                max_records=10,
            )
        except OCLError as exc:
            return error_text(exc)
        map_types = sorted({m.get("map_type") for m in mappings if m.get("map_type")})
        return as_json(
            {
                "from": {"source": from_source, "code": from_code},
                "to": {"source": to_source, "code": to_code},
                "mapping_exists": bool(mappings),
                "relationship": map_types or None,
                "confidence": 1.0 if mappings else 0.0,
                "confidence_band": "high" if mappings else "very low",
                "explanation": (
                    "An explicit OCL mapping links these concepts."
                    if mappings else
                    "No explicit OCL mapping links these concepts; any "
                    "equivalence would be inferred, not asserted by OCL."
                ),
                "supporting_evidence": {
                    "mapping_count": len(mappings),
                    "map_types": map_types,
                },
            }
        )

    @mcp.tool()
    async def confidence_score(term: str, candidate_name: str) -> str:
        """Return the lexical confidence score between two names.

        A transparent utility exposing the same similarity metric the other
        semantic tools use, so the model can score an arbitrary pair itself.

        Args:
            term: the source term.
            candidate_name: the candidate concept name.
        """
        score = _similarity(term, candidate_name)
        return as_json(
            {
                "term": term,
                "candidate_name": candidate_name,
                "confidence": score,
                "confidence_band": _confidence_band(score),
                "method": "difflib ratio + token-overlap bonus (0-1)",
            }
        )
