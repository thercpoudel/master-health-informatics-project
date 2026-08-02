"""Read-only MCP resources exposing live OCL context.

Resources are context the model can pull in without a tool call. Here they
surface the connected server's organizations and terminology sources, so the
model knows what is available before it starts querying.
"""

from __future__ import annotations

from ..client import get_client
from ..exceptions import OCLError
from ..models import summarize_source
from ..tools._util import as_json


def register(mcp) -> None:
    @mcp.resource("terminology://sources")
    async def terminology_sources() -> str:
        """Live list of terminology sources on the OCL server."""
        try:
            sources, meta = await get_client().paginate(
                "/sources/", max_records=200
            )
        except OCLError as exc:
            return f"Could not load sources: {exc}"
        return as_json(
            {
                "total_found": meta.get("num_found"),
                "sources": [
                    {
                        "id": s.get("id") or s.get("short_code"),
                        "name": s.get("name"),
                        "source_type": s.get("source_type"),
                        "owner": s.get("owner"),
                    }
                    for s in sources
                ],
            }
        )

    @mcp.resource("terminology://sources/{owner}/{source_id}")
    async def terminology_source_detail(owner: str, source_id: str) -> str:
        """Live detail for one terminology source."""
        try:
            source = await get_client().get(
                f"/orgs/{owner}/sources/{source_id}/", params={"verbose": "true"}
            )
        except OCLError as exc:
            return f"Could not load source: {exc}"
        return as_json(summarize_source(source))
