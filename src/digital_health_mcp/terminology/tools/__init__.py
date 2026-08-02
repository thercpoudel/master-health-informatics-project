"""MCP tool groups for the Nepal OCL terminology connector.

Each module exposes a ``register(mcp)`` function that attaches its tools to the
shared FastMCP server. ``register_all`` is a convenience that wires up every
group in one call.
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from . import (
    collections,
    concepts,
    mappings,
    organizations,
    search,
    semantic,
    sources,
    system,
    translation,
    validation,
)

_MODULES = (
    system,
    organizations,
    sources,
    collections,
    concepts,
    mappings,
    search,
    validation,
    translation,
    semantic,
)


def register_all(mcp: FastMCP) -> None:
    """Register every terminology tool group onto ``mcp``."""
    for module in _MODULES:
        module.register(mcp)
