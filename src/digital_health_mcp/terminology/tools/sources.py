"""Source tools: list, search and inspect OCL sources.

A *source* is a terminology / code system (SNOMED CT, ICD-11, a Nepal
dictionary, ...). The connector is generic: whatever sources exist on the
server are returned, so new terminologies added to OCL appear automatically
without any code change.
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from ..client import get_client, require_safe_segment
from ..exceptions import OCLError
from ..models import summarize_source
from ._util import as_json, error_text, owner_kind


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_sources(org_id: str = "", limit: int = 100) -> str:
        """List terminology sources (code systems) on the OCL server.

        Args:
            org_id: optional organization id to scope to (e.g. 'IHIMS'). Leave
                blank to list sources across all organizations.
            limit: maximum number of sources to return.
        """
        path = f"/orgs/{require_safe_segment(org_id, 'org_id')}/sources/" if org_id else "/sources/"
        try:
            sources, meta = await get_client().paginate(path, max_records=limit)
        except OCLError as exc:
            return error_text(exc)
        return as_json(
            {
                "total_found": meta.get("num_found"),
                "returned": len(sources),
                "sources": [summarize_source(s) for s in sources],
            }
        )

    @mcp.tool()
    async def search_sources(query: str, limit: int = 25) -> str:
        """Search sources by free text across names and descriptions.

        Args:
            query: text to match, e.g. 'ICD', 'SNOMED', 'medicine'.
            limit: maximum number of sources to return.
        """
        try:
            sources, meta = await get_client().paginate(
                "/sources/", params={"q": query}, max_records=limit
            )
        except OCLError as exc:
            return error_text(exc)
        return as_json(
            {
                "query": query,
                "total_found": meta.get("num_found"),
                "returned": len(sources),
                "sources": [summarize_source(s) for s in sources],
            }
        )

    @mcp.tool()
    async def get_source(
        owner: str, source_id: str, owner_type: str = "Organization"
    ) -> str:
        """Get details and statistics for one source.

        Includes default/supported locales and active concept/mapping counts,
        which are useful before searching within the source.

        Args:
            owner: owning organization (or user) id, e.g. 'IHIMS'.
            source_id: the source short code, e.g. 'SNOMEDCT', 'ICD11', 'OPTION'.
            owner_type: 'Organization' (default) or 'User'.
        """
        require_safe_segment(owner, "owner")
        require_safe_segment(source_id, "source_id")
        kind = owner_kind(owner_type)
        try:
            source = await get_client().get(
                f"/{kind}/{owner}/sources/{source_id}/", params={"verbose": "true"}
            )
        except OCLError as exc:
            return error_text(exc)
        detail = summarize_source(source)
        detail.update(
            {
                "concepts_url": source.get("concepts_url"),
                "mappings_url": source.get("mappings_url"),
                "custom_validation_schema": source.get("custom_validation_schema"),
            }
        )
        return as_json(detail)
