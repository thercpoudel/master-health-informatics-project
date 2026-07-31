"""Analytics tools: pull aggregated, analysis-ready values.

The analytics API is where most reporting questions are answered. These tools
accept either UIDs or relative period keywords (LAST_12_MONTHS, THIS_YEAR,
LAST_4_QUARTERS, etc.) and return named, tabular results.
"""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from ..client import dimension_params, get_client


def _rows_to_table(payload: dict) -> str:
    """Convert an analytics response into a compact, name-resolved table."""
    headers = [h["column"] for h in payload.get("headers", [])]
    rows = payload.get("rows", [])
    meta = payload.get("metaData", {}).get("items", {})

    def label(value: str) -> str:
        item = meta.get(value)
        return item["name"] if item and "name" in item else value

    out_lines = ["\t".join(headers)]
    for row in rows[:500]:
        out_lines.append("\t".join(label(c) for c in row))
    note = "" if len(rows) <= 500 else f"\n... ({len(rows)} rows, showing 500)"
    return "\n".join(out_lines) + note


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def get_analytics(
        data_dimension: str,
        org_units: str,
        periods: str,
        output_scheme: str = "NAME",
    ) -> str:
        """Run an aggregate analytics query and return a readable table.

        Args:
            data_dimension: one or more data element / indicator UIDs joined
                by ';' (semicolon). Find UIDs with search_metadata.
            org_units: org unit UIDs joined by ';', or a keyword such as
                USER_ORGUNIT, or a level like LEVEL-2.
            periods: period values joined by ';'. Accepts fixed periods
                (202401, 2024Q1, 2024) or relative keywords like
                LAST_12_MONTHS, THIS_YEAR, LAST_4_QUARTERS, LAST_5_YEARS.
            output_scheme: NAME (default) for readable labels, or UID.

        Example:
            data_dimension="fbfJHSPpUQD;cYeuwXTCPkU",
            org_units="ImspTQPwCqd", periods="LAST_12_MONTHS"
        """
        params = dimension_params(
            dimensions=[
                f"dx:{data_dimension}",
                f"pe:{periods}",
                f"ou:{org_units}",
            ]
        )
        params.append(("outputIdScheme", output_scheme))
        payload = get_client().get("analytics", params=params)
        if not payload.get("rows"):
            return "Query ran but returned no data for that combination."
        return _rows_to_table(payload)

    @mcp.tool()
    def get_analytics_raw(
        dimensions: list[str],
        filters: list[str] | None = None,
        output_scheme: str = "NAME",
    ) -> str:
        """Advanced analytics call with full control over dimensions.

        Pass raw dimension strings exactly as the DHIS2 analytics API expects,
        e.g. ["dx:UID;UID", "pe:LAST_12_MONTHS", "ou:UID"]. Use `filters` for
        dimensions you want fixed but not shown as columns. Prefer
        get_analytics for the common case.
        """
        params = dimension_params(dimensions, filters or [])
        params.append(("outputIdScheme", output_scheme))
        payload = get_client().get("analytics", params=params)
        return _rows_to_table(payload) if payload.get("rows") else (
            "No data for that combination."
        )

    @mcp.tool()
    def get_data_value_set(data_set: str, period: str, org_unit: str) -> str:
        """Fetch raw (non-aggregated) data values straight from data entry,
        for one dataset, period and org unit. Use when you need the exact
        captured values rather than analytics output.

        Args:
            data_set: dataset UID.
            period: a single period, e.g. 202401 or 2024Q1.
            org_unit: org unit UID.
        """
        data = get_client().get(
            "dataValueSets",
            params={"dataSet": data_set, "period": period, "orgUnit": org_unit},
        )
        values = data.get("dataValues", []) if isinstance(data, dict) else []
        if not values:
            return "No data values found for that dataset/period/org unit."
        return json.dumps(values, indent=2)
