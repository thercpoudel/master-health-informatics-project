"""Concept tools: search and inspect OCL concepts.

Concepts are the individual coded ideas inside a source (e.g. SNOMED CT
``840720007`` "Hypertension"). These tools cover free-text and code search,
language-aware search, full concept detail (names, synonyms, descriptions,
mappings) and version history.

All searches use OCL's real search API. Source-scoped searches are issued
against the source's own concepts endpoint (the reliable way to constrain to
one terminology); global searches hit ``/concepts/``.
"""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from ..client import OCLClient, get_client, require_safe_segment
from ..exceptions import OCLError
from ..models import summarize_concept, summarize_concept_detail
from ._util import as_json, error_text, owner_kind


def _concepts_path(owner: str, source: str, owner_type: str) -> str:
    """Build the concepts endpoint for a source, or the global one."""
    if owner and source:
        require_safe_segment(owner, "owner")
        require_safe_segment(source, "source")
        return f"/{owner_kind(owner_type)}/{owner}/sources/{source}/concepts/"
    return "/concepts/"


async def _run_search(
    client: OCLClient,
    query: str,
    *,
    owner: str,
    source: str,
    owner_type: str,
    locale: str | None,
    include_retired: bool,
    limit: int,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    params: dict[str, Any] = {"q": query, "verbose": "true"}
    if locale:
        params["locale"] = locale
    if include_retired:
        params["includeRetired"] = "true"
    if extra:
        params.update(extra)
    path = _concepts_path(owner, source, owner_type)
    concepts, meta = await client.paginate(path, params=params, max_records=limit)
    return {
        "query": query,
        "scope": source or "all sources",
        "total_found": meta.get("num_found"),
        "returned": len(concepts),
        "concepts": [summarize_concept(c) for c in concepts],
    }


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def search_concept(
        query: str,
        owner: str = "",
        source: str = "",
        locale: str = "",
        include_retired: bool = False,
        limit: int = 25,
        owner_type: str = "Organization",
    ) -> str:
        """Search concepts by free text (the primary discovery tool).

        Matches concept ids, preferred names and synonyms in any locale, so it
        works for English or Nepali terms alike ('Hypertension', 'HTN',
        'उच्च रक्तचाप', 'गर्भावस्था').

        Args:
            query: search text.
            owner: optional organization id to constrain the search.
            source: optional source short code (e.g. 'SNOMEDCT', 'ICD11',
                'OPTION'); requires owner. Omit to search across all sources.
            locale: optional locale filter, e.g. 'en' or 'ne'.
            include_retired: include retired concepts (default false).
            limit: maximum number of concepts to return.
            owner_type: 'Organization' (default) or 'User'.
        """
        try:
            result = await _run_search(
                get_client(), query,
                owner=owner, source=source, owner_type=owner_type,
                locale=locale or None, include_retired=include_retired, limit=limit,
            )
        except OCLError as exc:
            return error_text(exc)
        return as_json(result)

    @mcp.tool()
    async def lookup_concept(
        owner: str, source: str, code: str, owner_type: str = "Organization"
    ) -> str:
        """Look up one concept by its exact code within a source.

        Returns the full concept including all names (synonyms) and
        descriptions. Use this when you already know the source and code.

        Args:
            owner: owning organization id, e.g. 'IHIMS'.
            source: source short code, e.g. 'SNOMEDCT'.
            code: the concept id/code, e.g. '840720007'.
            owner_type: 'Organization' (default) or 'User'.
        """
        require_safe_segment(owner, "owner")
        require_safe_segment(source, "source")
        require_safe_segment(code, "code")
        kind = owner_kind(owner_type)
        try:
            concept = await get_client().get(
                f"/{kind}/{owner}/sources/{source}/concepts/{code}/"
            )
        except OCLError as exc:
            return error_text(exc)
        return as_json(summarize_concept_detail(concept))

    @mcp.tool()
    async def concept_details(
        owner: str, source: str, code: str, owner_type: str = "Organization"
    ) -> str:
        """Get a concept with its names, descriptions AND mappings.

        Like ``lookup_concept`` but also resolves direct and inverse mappings,
        so you can see what this concept maps to (e.g. its SAME-AS equivalents
        in other terminologies) and what maps to it.

        Args:
            owner: owning organization id.
            source: source short code.
            code: the concept id/code.
            owner_type: 'Organization' (default) or 'User'.
        """
        require_safe_segment(owner, "owner")
        require_safe_segment(source, "source")
        require_safe_segment(code, "code")
        kind = owner_kind(owner_type)
        try:
            concept = await get_client().get(
                f"/{kind}/{owner}/sources/{source}/concepts/{code}/",
                params={
                    "includeMappings": "true",
                    "includeInverseMappings": "true",
                },
            )
        except OCLError as exc:
            return error_text(exc)
        return as_json(summarize_concept_detail(concept))

    @mcp.tool()
    async def search_by_name(
        name: str,
        owner: str = "",
        source: str = "",
        limit: int = 25,
        owner_type: str = "Organization",
    ) -> str:
        """Search concepts by preferred name or display name.

        Args:
            name: the name text to match, e.g. 'High Blood Pressure'.
            owner: optional organization id to constrain the search.
            source: optional source short code (requires owner).
            limit: maximum number of concepts to return.
            owner_type: 'Organization' (default) or 'User'.
        """
        try:
            result = await _run_search(
                get_client(), name,
                owner=owner, source=source, owner_type=owner_type,
                locale=None, include_retired=False, limit=limit,
            )
        except OCLError as exc:
            return error_text(exc)
        return as_json(result)

    @mcp.tool()
    async def search_by_code(
        code: str,
        owner: str = "",
        source: str = "",
        limit: int = 25,
        owner_type: str = "Organization",
    ) -> str:
        """Search concepts by code / id (exact or partial).

        If ``owner`` and ``source`` are given, an exact-code lookup is tried
        first for a precise hit; otherwise a search across sources is run.

        Args:
            code: the concept code, e.g. '840720007' or 'HTN'.
            owner: optional organization id.
            source: optional source short code (requires owner).
            limit: maximum number of concepts to return.
            owner_type: 'Organization' (default) or 'User'.
        """
        client = get_client()
        # Precise path when fully qualified: fetch the concept directly.
        if owner and source and code:
            require_safe_segment(owner, "owner")
            require_safe_segment(source, "source")
            require_safe_segment(code, "code")
            kind = owner_kind(owner_type)
            try:
                concept = await client.get(
                    f"/{kind}/{owner}/sources/{source}/concepts/{code}/"
                )
                return as_json(
                    {
                        "match": "exact",
                        "concept": summarize_concept_detail(concept),
                    }
                )
            except OCLError:
                pass  # fall back to a search below
        try:
            result = await _run_search(
                client, code,
                owner=owner, source=source, owner_type=owner_type,
                locale=None, include_retired=False, limit=limit,
            )
        except OCLError as exc:
            return error_text(exc)
        result["match"] = "search"
        return as_json(result)

    @mcp.tool()
    async def search_by_synonym(
        synonym: str,
        owner: str = "",
        source: str = "",
        limit: int = 25,
        owner_type: str = "Organization",
    ) -> str:
        """Search concepts by synonym / alternative name.

        OCL's text search matches all name types (fully specified, short,
        synonyms), so acronyms like 'ANC' or alternative spellings resolve to
        their concepts.

        Args:
            synonym: the alternative term, e.g. 'ANC', 'HTN'.
            owner: optional organization id.
            source: optional source short code (requires owner).
            limit: maximum number of concepts to return.
            owner_type: 'Organization' (default) or 'User'.
        """
        try:
            result = await _run_search(
                get_client(), synonym,
                owner=owner, source=source, owner_type=owner_type,
                locale=None, include_retired=False, limit=limit,
            )
        except OCLError as exc:
            return error_text(exc)
        return as_json(result)

    @mcp.tool()
    async def search_by_language(
        query: str,
        locale: str,
        owner: str = "",
        source: str = "",
        limit: int = 25,
        owner_type: str = "Organization",
    ) -> str:
        """Search concepts restricted to one language/locale.

        Args:
            query: search text in the target language, e.g. 'गर्भावस्था'.
            locale: locale code, e.g. 'ne' (Nepali) or 'en' (English).
            owner: optional organization id.
            source: optional source short code (requires owner).
            limit: maximum number of concepts to return.
            owner_type: 'Organization' (default) or 'User'.
        """
        try:
            result = await _run_search(
                get_client(), query,
                owner=owner, source=source, owner_type=owner_type,
                locale=locale, include_retired=False, limit=limit,
            )
        except OCLError as exc:
            return error_text(exc)
        return as_json(result)

    @mcp.tool()
    async def list_concept_versions(
        owner: str, source: str, code: str, owner_type: str = "Organization"
    ) -> str:
        """List the version history of a concept.

        Args:
            owner: owning organization id.
            source: source short code.
            code: the concept id/code.
            owner_type: 'Organization' (default) or 'User'.
        """
        require_safe_segment(owner, "owner")
        require_safe_segment(source, "source")
        require_safe_segment(code, "code")
        kind = owner_kind(owner_type)
        try:
            versions, _meta = await get_client().get_list(
                f"/{kind}/{owner}/sources/{source}/concepts/{code}/versions/"
            )
        except OCLError as exc:
            return error_text(exc)
        return as_json(
            {
                "concept": code,
                "version_count": len(versions),
                "versions": [
                    {
                        "version": v.get("version"),
                        "is_latest_version": v.get("is_latest_version"),
                        "update_comment": v.get("update_comment"),
                        "version_created_on": v.get("version_created_on"),
                        "version_created_by": v.get("version_created_by"),
                        "version_url": v.get("version_url"),
                    }
                    for v in versions
                ],
            }
        )
