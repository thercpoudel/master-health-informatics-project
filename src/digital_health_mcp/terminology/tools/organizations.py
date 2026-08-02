"""Organization tools: list and inspect OCL organizations.

Organizations are the top-level owners in OCL (e.g. ``IHIMS``, ``OCL``,
``ISO``). Sources and collections hang off an organization.
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from ..client import get_client, require_safe_segment
from ..exceptions import OCLError
from ..models import summarize_org
from ._util import as_json, error_text


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_organizations(limit: int = 50) -> str:
        """List organizations published on the OCL server.

        Args:
            limit: maximum number of organizations to return (follows OCL
                pagination internally).
        """
        try:
            orgs, meta = await get_client().paginate(
                "/orgs/", max_records=limit
            )
        except OCLError as exc:
            return error_text(exc)
        return as_json(
            {
                "total_found": meta.get("num_found"),
                "returned": len(orgs),
                "organizations": [summarize_org(o) for o in orgs],
            }
        )

    @mcp.tool()
    async def get_organization(org_id: str) -> str:
        """Get details for one organization, including its source/collection URLs.

        Args:
            org_id: the organization id, e.g. 'IHIMS'.
        """
        require_safe_segment(org_id, "org_id")
        try:
            org = await get_client().get(f"/orgs/{org_id}/")
        except OCLError as exc:
            return error_text(exc)
        detail = summarize_org(org)
        detail.update(
            {
                "sources_url": org.get("sources_url"),
                "collections_url": org.get("collections_url"),
                "public_sources": org.get("public_sources"),
                "public_collections": org.get("public_collections"),
                "company": org.get("company"),
            }
        )
        return as_json(detail)
