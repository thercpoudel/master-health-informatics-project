"""System tools: prove the connection works and describe the OCL server."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from ..client import get_client
from ..exceptions import OCLError
from ._util import as_json, error_text


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def terminology_ping() -> str:
        """Test the connection to the configured OCL terminology server.

        Fetches the organizations listing (a cheap public endpoint) and
        reports whether OCL is reachable. Call this first when
        troubleshooting the terminology connector.
        """
        client = get_client()
        try:
            _items, meta = await client.get_list("/orgs/", params={"limit": 1})
        except OCLError as exc:
            return f"Connection FAILED: {exc}"
        return as_json(
            {
                "status": "Connection OK",
                "api_base": client.settings.api_base,
                "organizations_found": meta.get("num_found"),
                "authenticated": client.settings.uses_token,
            }
        )

    @mcp.tool()
    async def terminology_status() -> str:
        """Report connector configuration and cache statistics.

        Returns the effective settings (base URL, timeouts, retry and cache
        configuration) and live cache hit/miss counters. Does not contact the
        server.
        """
        client = get_client()
        s = client.settings
        return as_json(
            {
                "api_base": s.api_base,
                "authenticated": s.uses_token,
                "verify_ssl": s.verify_ssl,
                "request_timeout_seconds": s.timeout,
                "max_retries": s.max_retries,
                "cache": client.cache.stats(),
            }
        )

    @mcp.tool()
    async def terminology_version() -> str:
        """Report the OCL API version and standard checksum of the server.

        Reads the ``X-OCL-API-VERSION`` header exposed by the OCL backend so
        you can confirm which OCLAPI2 build Nepal OCL is running.
        """
        client = get_client()
        try:
            response = await client._request("GET", "/orgs/", params={"limit": 1})
        except OCLError as exc:
            return error_text(exc)
        h = response.headers
        return as_json(
            {
                "api_base": client.settings.api_base,
                "ocl_api_version": h.get("X-OCL-API-VERSION"),
                "request_user": h.get("X-OCL-REQUEST-USER"),
                "server": h.get("Server"),
            }
        )
