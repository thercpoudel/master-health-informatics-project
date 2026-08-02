"""Collection tools: list, search, inspect and expand OCL collections.

A *collection* is a curated set of concepts and mappings (comparable to a FHIR
ValueSet). Nepal OCL uses collections for things like HMIS registers. Expanding
a collection resolves the concepts it contains.
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from ..client import get_client, require_safe_segment
from ..exceptions import OCLError
from ..models import summarize_collection, summarize_concept
from ._util import as_json, error_text, owner_kind


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def list_collections(org_id: str = "", limit: int = 100) -> str:
        """List collections (value sets) on the OCL server.

        Args:
            org_id: optional organization id to scope to (e.g. 'IHIMS').
            limit: maximum number of collections to return.
        """
        path = (
            f"/orgs/{require_safe_segment(org_id, 'org_id')}/collections/"
            if org_id
            else "/collections/"
        )
        try:
            colls, meta = await get_client().paginate(path, max_records=limit)
        except OCLError as exc:
            return error_text(exc)
        return as_json(
            {
                "total_found": meta.get("num_found"),
                "returned": len(colls),
                "collections": [summarize_collection(c) for c in colls],
            }
        )

    @mcp.tool()
    async def search_collections(query: str, limit: int = 25) -> str:
        """Search collections by free text.

        Args:
            query: text to match, e.g. 'register', 'TB', 'NCD'.
            limit: maximum number of collections to return.
        """
        try:
            colls, meta = await get_client().paginate(
                "/collections/", params={"q": query}, max_records=limit
            )
        except OCLError as exc:
            return error_text(exc)
        return as_json(
            {
                "query": query,
                "total_found": meta.get("num_found"),
                "returned": len(colls),
                "collections": [summarize_collection(c) for c in colls],
            }
        )

    @mcp.tool()
    async def get_collection(
        owner: str, collection_id: str, owner_type: str = "Organization"
    ) -> str:
        """Get details for one collection.

        Args:
            owner: owning organization (or user) id, e.g. 'IHIMS'.
            collection_id: the collection id, e.g. 'HMIS5.9'.
            owner_type: 'Organization' (default) or 'User'.
        """
        require_safe_segment(owner, "owner")
        require_safe_segment(collection_id, "collection_id")
        kind = owner_kind(owner_type)
        try:
            coll = await get_client().get(
                f"/{kind}/{owner}/collections/{collection_id}/",
                params={"verbose": "true"},
            )
        except OCLError as exc:
            return error_text(exc)
        return as_json(summarize_collection(coll))

    @mcp.tool()
    async def expand_collection(
        owner: str,
        collection_id: str,
        limit: int = 100,
        owner_type: str = "Organization",
    ) -> str:
        """Expand a collection: list the concepts it contains.

        Args:
            owner: owning organization (or user) id, e.g. 'IHIMS'.
            collection_id: the collection id, e.g. 'HMIS5.9'.
            limit: maximum number of concepts to return.
            owner_type: 'Organization' (default) or 'User'.
        """
        require_safe_segment(owner, "owner")
        require_safe_segment(collection_id, "collection_id")
        kind = owner_kind(owner_type)
        try:
            concepts, meta = await get_client().paginate(
                f"/{kind}/{owner}/collections/{collection_id}/concepts/",
                max_records=limit,
            )
        except OCLError as exc:
            return error_text(exc)
        return as_json(
            {
                "collection": collection_id,
                "total_concepts": meta.get("num_found"),
                "returned": len(concepts),
                "concepts": [summarize_concept(c) for c in concepts],
            }
        )
