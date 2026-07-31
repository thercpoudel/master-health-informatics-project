"""Tracker and event data tools (individual-level program data)."""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from ..client import get_client


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def get_events(program: str, org_unit: str, limit: int = 50,
                   occurred_after: str = "", occurred_before: str = "") -> str:
        """Query event data for a program via the tracker API.

        Args:
            program: program UID (find it with list_programs).
            org_unit: org unit UID to scope the query.
            limit: max events to return.
            occurred_after: optional ISO date (YYYY-MM-DD) lower bound.
            occurred_before: optional ISO date (YYYY-MM-DD) upper bound.
        """
        params = {
            "program": program,
            "orgUnit": org_unit,
            "pageSize": limit,
            "fields": "event,occurredAt,orgUnit,status,"
            "dataValues[dataElement,value]",
        }
        if occurred_after:
            params["occurredAfter"] = occurred_after
        if occurred_before:
            params["occurredBefore"] = occurred_before
        data = get_client().get("tracker/events", params=params)
        events = data.get("instances", data.get("events", []))
        return json.dumps(events, indent=2) if events else "No events found."

    @mcp.tool()
    def get_enrollments(program: str, org_unit: str, limit: int = 50) -> str:
        """Query enrollments (tracked entities entering a program).

        Args:
            program: program UID.
            org_unit: org unit UID.
            limit: max enrollments.
        """
        params = {
            "program": program,
            "orgUnit": org_unit,
            "pageSize": limit,
            "fields": "enrollment,enrolledAt,status,trackedEntity",
        }
        data = get_client().get("tracker/enrollments", params=params)
        items = data.get("instances", data.get("enrollments", []))
        return json.dumps(items, indent=2) if items else "No enrollments found."
