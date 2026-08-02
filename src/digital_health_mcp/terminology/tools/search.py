"""Unified search tool: query any OCL resource type from one entry point.

Concepts have their own rich search tools in :mod:`concepts`; this module adds
a single ``terminology_search`` that fans out across resource types (concepts,
sources, collections, organizations, mappings) so the model can do a broad
"what is there about X?" query without knowing which endpoint to hit.
"""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from ..client import OCLClient, get_client
from ..exceptions import OCLError
from ..models import (
    summarize_collection,
    summarize_concept,
    summarize_mapping,
    summarize_org,
    summarize_source,
)
from ._util import as_json, error_text

_RESOURCES: dict[str, tuple[str, Any]] = {
    "concepts": ("/concepts/", summarize_concept),
    "sources": ("/sources/", summarize_source),
    "collections": ("/collections/", summarize_collection),
    "organizations": ("/orgs/", summarize_org),
    "mappings": ("/mappings/", summarize_mapping),
}


async def _search_one(
    client: OCLClient, path: str, summariser: Any, query: str, limit: int
) -> dict[str, Any]:
    items, meta = await client.paginate(
        path, params={"q": query}, max_records=limit
    )
    return {
        "total_found": meta.get("num_found"),
        "returned": len(items),
        "results": [summariser(i) for i in items],
    }


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def terminology_search(
        query: str,
        resource_types: list[str] | None = None,
        limit: int = 15,
    ) -> str:
        """Search across OCL resource types in one call.

        Args:
            query: free-text search, e.g. 'hypertension', 'गर्भावस्था', 'TB'.
            resource_types: which types to search; any of 'concepts',
                'sources', 'collections', 'organizations', 'mappings'.
                Defaults to concepts + sources + collections.
            limit: maximum results per resource type.
        """
        selected = resource_types or ["concepts", "sources", "collections"]
        unknown = [r for r in selected if r not in _RESOURCES]
        if unknown:
            return as_json(
                {
                    "error": f"Unknown resource_types: {unknown}",
                    "valid": sorted(_RESOURCES),
                }
            )
        client = get_client()
        out: dict[str, Any] = {"query": query, "results_by_type": {}}
        for rtype in selected:
            path, summariser = _RESOURCES[rtype]
            try:
                out["results_by_type"][rtype] = await _search_one(
                    client, path, summariser, query, limit
                )
            except OCLError as exc:
                out["results_by_type"][rtype] = {"error": error_text(exc)}
        return as_json(out)
