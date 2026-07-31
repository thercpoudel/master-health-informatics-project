"""Connection and server-description tools: prove the link works and
describe the connected FHIR server."""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from ..client import FHIRError, get_client


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def fhir_ping() -> str:
        """Test the connection to the configured FHIR server.

        Fetches the CapabilityStatement and returns the FHIR version and
        software name, or a clear error if the server is unreachable or
        credentials are wrong. Call this first when troubleshooting.
        """
        try:
            cap = get_client().get("metadata")
        except FHIRError as exc:
            return f"Connection FAILED: {exc}"
        software = cap.get("software", {}) if isinstance(cap, dict) else {}
        summary = {
            "fhirVersion": cap.get("fhirVersion"),
            "software": software.get("name"),
            "softwareVersion": software.get("version"),
            "implementation": cap.get("implementation", {}).get("description"),
        }
        return "Connection OK\n" + json.dumps(summary, indent=2)

    @mcp.tool()
    def fhir_capability_statement(resource_type: str = "") -> str:
        """Describe what the server supports: resource types, interactions
        (read, search, create, update, ...), and search parameters.

        Args:
            resource_type: optional resource type to filter down to, e.g.
                'Patient'. Leave blank for a summary of every resource type.
        """
        cap = get_client().get("metadata")
        rest = cap.get("rest", [{}])[0] if cap.get("rest") else {}
        resources = rest.get("resource", [])
        if resource_type:
            resources = [r for r in resources if r.get("type") == resource_type]
            if not resources:
                return f"'{resource_type}' is not listed in the CapabilityStatement."
        summary = [
            {
                "type": r.get("type"),
                "interactions": [i.get("code") for i in r.get("interaction", [])],
                "searchParams": [p.get("name") for p in r.get("searchParam", [])],
            }
            for r in resources
        ]
        return json.dumps(summary, indent=2)
