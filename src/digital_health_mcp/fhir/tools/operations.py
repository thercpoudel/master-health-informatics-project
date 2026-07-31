"""Named FHIR operations: $validate, Patient/$everything, and Bundle export."""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from ..client import get_client, require_safe_segment


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def fhir_validate(resource_type: str, resource: dict, profile: str = "") -> str:
        """Validate a resource against the server's rules ($validate) without
        persisting it. Returns an OperationOutcome describing any issues.

        Args:
            resource_type: FHIR resource type, e.g. 'Patient'.
            resource: the resource body to validate.
            profile: optional canonical URL of a StructureDefinition profile
                to validate against.
        """
        require_safe_segment(resource_type, "resource_type")
        params = {"profile": profile} if profile else None
        outcome = get_client().post(
            f"{resource_type}/$validate", json=resource, params=params
        )
        return json.dumps(outcome, indent=2)

    @mcp.tool()
    def patient_everything(
        patient_id: str, since: str = "", resource_types: str = ""
    ) -> str:
        """Fetch everything known about a patient ($everything): the patient
        record plus all linked clinical resources (encounters, conditions,
        observations, medications, etc.) in one call.

        Args:
            patient_id: the Patient resource's logical id.
            since: optional ISO date-time; only include resources updated
                since this instant.
            resource_types: optional comma-separated resource types to limit
                the result to, e.g. 'Observation,Condition'.
        """
        require_safe_segment(patient_id, "patient_id")
        params: dict[str, str] = {}
        if since:
            params["_since"] = since
        if resource_types:
            params["_type"] = resource_types
        bundle = get_client().get(f"Patient/{patient_id}/$everything", params=params)
        entries = bundle.get("entry", []) if isinstance(bundle, dict) else []
        if not entries:
            return "No resources found for this patient."
        return json.dumps([e.get("resource", e) for e in entries], indent=2)

    @mcp.tool()
    def export_bundle(
        resource_type: str,
        params: dict[str, str] | None = None,
        limit: int = 200,
        bundle_type: str = "collection",
    ) -> str:
        """Export a set of resources as a single FHIR Bundle document, for
        backing up or transferring data between systems. Follows search
        pagination internally, then repackages the resources into one Bundle.

        Args:
            resource_type: FHIR resource type to export, e.g. 'Patient'.
            params: optional FHIR search parameters to filter what gets
                exported.
            limit: max resources to include.
            bundle_type: Bundle.type to use, e.g. 'collection' (default) or
                'searchset'.
        """
        require_safe_segment(resource_type, "resource_type")
        resources = get_client().get_all_bundle_entries(
            resource_type, params=dict(params or {}), max_records=limit
        )
        bundle = {
            "resourceType": "Bundle",
            "type": bundle_type,
            "total": len(resources),
            "entry": [{"resource": r} for r in resources],
        }
        return json.dumps(bundle, indent=2)
