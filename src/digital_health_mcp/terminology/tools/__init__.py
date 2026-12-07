"""MCP tool groups for the terminology connector.

Nine tools, shaped after the FHIR terminology-service operations, front every
configured terminology server (Nepal OCL by default, plus any FHIR
terminology server in ``TERMINOLOGY_SERVERS``):

* ``core``      -- terminology_status, _search, _lookup, _validate
* ``mapping``   -- terminology_translate, _relations, _compare
* ``discovery`` -- terminology_browse, _suggest

Each module exposes ``register(mcp)``; ``register_all`` wires up all three.
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from . import core, discovery, mapping

_MODULES = (core, mapping, discovery)


def register_all(mcp: FastMCP) -> None:
    """Register every terminology tool group onto ``mcp``."""
    for module in _MODULES:
        module.register(mcp)
