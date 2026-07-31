"""Search tools: query FHIR resources by search parameters."""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from ..client import get_client, require_safe_segment


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def fhir_search(
        resource_type: str, params: dict[str, str] | None = None, limit: int = 50
    ) -> str:
        """Search a FHIR resource type and return matching resources.

        Follows server-side pagination internally, so `limit` is the total
        number of resources returned, not a single page size.

        Args:
            resource_type: FHIR resource type, e.g. 'Patient', 'Observation'.
            params: FHIR search parameters, e.g. {"family": "Smith",
                "birthdate": "ge1990-01-01"}. Omit for all resources of that
                type (subject to `limit`).
            limit: max resources to return.
        """
        require_safe_segment(resource_type, "resource_type")
        resources = get_client().get_all_bundle_entries(
            resource_type, params=dict(params or {}), max_records=limit
        )
        if not resources:
            return f"No {resource_type} resources matched."
        return json.dumps(resources, indent=2)
