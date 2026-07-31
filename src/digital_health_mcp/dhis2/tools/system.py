"""Connection and system tools: prove the link works and describe the instance."""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from ..client import DHIS2Error, get_client


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def dhis2_ping() -> str:
        """Test the connection to the configured DHIS2 instance.

        Returns the instance version, revision and server date, or a clear
        error if the instance is unreachable or credentials are wrong. Call
        this first when troubleshooting.
        """
        try:
            info = get_client().get("system/info")
        except DHIS2Error as exc:
            return f"Connection FAILED: {exc}"
        keys = ("version", "revision", "serverDate", "contextPath", "calendar")
        summary = {k: info.get(k) for k in keys if k in info}
        return "Connection OK\n" + json.dumps(summary, indent=2)

    @mcp.tool()
    def dhis2_whoami() -> str:
        """Return the authenticated user: name, username, roles and the
        organisation units they are assigned to. Useful for confirming which
        data the account can see.
        """
        me = get_client().get(
            "me",
            params={
                "fields": "id,name,username,"
                "userRoles[name],organisationUnits[id,name]"
            },
        )
        return json.dumps(me, indent=2)

    @mcp.tool()
    def dhis2_api_overview() -> str:
        """List the main resource collections the instance exposes (data
        elements, indicators, programs, etc.) so you know what is queryable.
        """
        res = get_client().get("resources")
        items = res.get("resources", []) if isinstance(res, dict) else []
        lines = sorted(
            f"- {r.get('displayName', r.get('singular'))}: {r.get('href','')}"
            for r in items
        )
        return "Available API resources:\n" + "\n".join(lines)
