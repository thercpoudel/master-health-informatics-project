"""Generic CRUD tools for any FHIR R5 resource type.

These operate on whatever resourceType you pass in (Patient, Observation,
Encounter, Condition, ...), so there is no need for one tool per resource.
"""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from ..client import get_client, require_safe_segment


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def fhir_read(resource_type: str, resource_id: str) -> str:
        """Read a single FHIR resource by type and id.

        Args:
            resource_type: FHIR resource type, e.g. 'Patient', 'Observation'.
            resource_id: the resource's logical id.
        """
        require_safe_segment(resource_type, "resource_type")
        require_safe_segment(resource_id, "resource_id")
        data = get_client().get(f"{resource_type}/{resource_id}")
        return json.dumps(data, indent=2)

    @mcp.tool()
    def fhir_create(resource_type: str, resource: dict) -> str:
        """Create a new FHIR resource.

        Args:
            resource_type: FHIR resource type, e.g. 'Patient'.
            resource: the resource body, including a "resourceType" field
                matching `resource_type`.
        """
        require_safe_segment(resource_type, "resource_type")
        created = get_client().post(resource_type, json=resource)
        return json.dumps(created, indent=2)

    @mcp.tool()
    def fhir_update(resource_type: str, resource_id: str, resource: dict) -> str:
        """Replace an existing FHIR resource (full update).

        Args:
            resource_type: FHIR resource type, e.g. 'Patient'.
            resource_id: the resource's logical id.
            resource: the complete new resource body, including
                "resourceType" and "id" matching the arguments.
        """
        require_safe_segment(resource_type, "resource_type")
        require_safe_segment(resource_id, "resource_id")
        updated = get_client().put(f"{resource_type}/{resource_id}", json=resource)
        return json.dumps(updated, indent=2)

    @mcp.tool()
    def fhir_patch(resource_type: str, resource_id: str, patch_document: list) -> str:
        """Partially update a FHIR resource with a JSON Patch (RFC 6902)
        document, changing only the fields specified.

        Args:
            resource_type: FHIR resource type, e.g. 'Patient'.
            resource_id: the resource's logical id.
            patch_document: a JSON Patch array, e.g.
                [{"op": "replace", "path": "/active", "value": false}].
        """
        require_safe_segment(resource_type, "resource_type")
        require_safe_segment(resource_id, "resource_id")
        patched = get_client().patch(f"{resource_type}/{resource_id}", patch_document)
        return json.dumps(patched, indent=2)

    @mcp.tool()
    def fhir_delete(resource_type: str, resource_id: str) -> str:
        """Delete a FHIR resource by type and id.

        Args:
            resource_type: FHIR resource type, e.g. 'Patient'.
            resource_id: the resource's logical id.
        """
        require_safe_segment(resource_type, "resource_type")
        require_safe_segment(resource_id, "resource_id")
        get_client().delete(f"{resource_type}/{resource_id}")
        return f"Deleted {resource_type}/{resource_id}."
