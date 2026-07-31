"""Metadata discovery tools.

These let the model find the UIDs it needs (org units, data elements,
indicators, datasets, programs) by searching on human-readable names, so a
user never has to know a single DHIS2 identifier.
"""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from ..client import get_client, require_safe_segment

# Metadata collections the generic search understands.
_COLLECTIONS = {
    "dataElement": ("dataElements", "id,name,valueType,domainType"),
    "indicator": ("indicators", "id,name,numeratorDescription"),
    "dataSet": ("dataSets", "id,name,periodType"),
    "program": ("programs", "id,name,programType"),
    "organisationUnit": ("organisationUnits", "id,name,level,path"),
    "categoryOptionCombo": ("categoryOptionCombos", "id,name"),
    "optionSet": ("optionSets", "id,name"),
}


def _ilike(field: str = "name") -> str:
    return f"{field}:ilike:"


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def search_metadata(query: str, object_type: str = "dataElement",
                        limit: int = 25) -> str:
        """Search any metadata collection by name and return matching UIDs.

        Args:
            query: text to match on the object name (case-insensitive).
            object_type: one of dataElement, indicator, dataSet, program,
                organisationUnit, categoryOptionCombo, optionSet.
            limit: max rows to return.
        """
        if object_type not in _COLLECTIONS:
            return (
                f"Unknown object_type '{object_type}'. Choose from: "
                + ", ".join(_COLLECTIONS)
            )
        path, fields = _COLLECTIONS[object_type]
        rows = get_client().get_all(
            path,
            object_key=path,
            params={"fields": fields, "filter": _ilike() + query},
            max_records=limit,
        )
        if not rows:
            return f"No {object_type} matched '{query}'."
        return json.dumps(rows, indent=2)

    @mcp.tool()
    def list_org_units(query: str = "", level: int | None = None,
                       limit: int = 50) -> str:
        """List or search organisation units.

        Args:
            query: optional name filter (case-insensitive substring).
            level: optional hierarchy level (1=national, higher=more local).
            limit: max rows.
        """
        params: dict = {"fields": "id,name,level,path,parent[id,name]"}
        filters = []
        if query:
            filters.append(_ilike() + query)
        if level is not None:
            filters.append(f"level:eq:{level}")
        if filters:
            params["filter"] = filters
        rows = get_client().get_all(
            "organisationUnits", "organisationUnits", params, max_records=limit
        )
        if not rows:
            return "No organisation units matched."
        return json.dumps(rows, indent=2)

    @mcp.tool()
    def org_unit_children(org_unit_id: str) -> str:
        """Return the direct children of an organisation unit, for walking the
        hierarchy down from a district to facilities.

        Args:
            org_unit_id: the parent org unit UID.
        """
        require_safe_segment(org_unit_id, "org_unit_id")
        data = get_client().get(
            f"organisationUnits/{org_unit_id}",
            params={"fields": "id,name,children[id,name,level]"},
        )
        return json.dumps(data.get("children", data), indent=2)

    @mcp.tool()
    def list_data_sets(query: str = "", limit: int = 50) -> str:
        """List datasets (data entry forms) with their period type and the
        data elements they contain. Use this to discover what aggregate data
        the instance collects.
        """
        params = {
            "fields": "id,name,periodType,"
            "dataSetElements[dataElement[id,name]]"
        }
        if query:
            params["filter"] = _ilike() + query
        rows = get_client().get_all(
            "dataSets", "dataSets", params, max_records=limit
        )
        return json.dumps(rows, indent=2) if rows else "No datasets found."

    @mcp.tool()
    def list_programs(query: str = "", limit: int = 50) -> str:
        """List tracker and event programs with their stages. Use this before
        querying tracker/event data.
        """
        params = {
            "fields": "id,name,programType,"
            "programStages[id,name]"
        }
        if query:
            params["filter"] = _ilike() + query
        rows = get_client().get_all(
            "programs", "programs", params, max_records=limit
        )
        return json.dumps(rows, indent=2) if rows else "No programs found."
