"""MCP tools for the cross-standard interoperability flows."""

from __future__ import annotations

import asyncio
import json

from mcp.server.fastmcp import FastMCP

from ..dhis2.client import dimension_params
from ..dhis2.client import get_client as get_dhis2_client
from ..terminology.client import get_client as get_ocl_client
from ..terminology.registry import get_registry
from .codings import validate_resource_codings
from .measure_report import analytics_to_measure_reports


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def dhis2_analytics_to_fhir(
        data_dimension: str,
        org_units: str,
        periods: str,
        measure_url: str = "",
    ) -> str:
        """Pull aggregate data from DHIS2 and return it as HL7 FHIR R5
        MeasureReport resources in a Bundle (one report per org unit and
        period, one group per data element / indicator).

        Periods are converted to FHIR dates only for ISO-calendar DHIS2
        instances; on other calendars (e.g. Nepali) the affected rows are
        listed in an OperationOutcome instead of being converted wrongly.

        Args:
            data_dimension: data element / indicator UIDs joined by ';'.
            org_units: org unit UIDs joined by ';' (or USER_ORGUNIT).
            periods: DHIS2 periods joined by ';', e.g. '202401;202402' or
                'LAST_12_MONTHS'.
            measure_url: optional canonical URL of the FHIR Measure these
                values report against.
        """
        client = get_dhis2_client()
        params = dimension_params(
            dimensions=[f"dx:{data_dimension}", f"pe:{periods}", f"ou:{org_units}"]
        )
        params.append(("outputIdScheme", "UID"))
        payload, info = await asyncio.gather(
            asyncio.to_thread(client.get, "analytics", params),
            asyncio.to_thread(client.get, "system/info"),
        )
        bundle = analytics_to_measure_reports(
            payload,
            base_url=client.settings.base_url,
            calendar=(info or {}).get("calendar", "iso8601"),
            measure_url=measure_url or None,
        )
        return json.dumps(bundle, indent=2, ensure_ascii=False)

    @mcp.tool()
    async def fhir_check_codings(resource: dict, target_system: str = "") -> str:
        """Validate every Coding in a FHIR resource against the terminology
        servers and return a FHIR OperationOutcome.

        Each coding's `system` URI (e.g. http://snomed.info/sct) is routed to
        the server configured for it (Nepal OCL by default); the code is
        checked for existence, retirement and display-text agreement. With
        `target_system`, equivalent codes in that system are looked up through
        the server's mappings.

        Args:
            resource: any FHIR resource (Condition, Observation, ...).
            target_system: optional code-system URI to translate into, e.g.
                'http://id.who.int/icd/release/11/mms'.
        """
        report = await validate_resource_codings(
            resource, get_ocl_client(), target_system=target_system,
            registry=get_registry(),
        )
        return json.dumps(report, indent=2, ensure_ascii=False)
