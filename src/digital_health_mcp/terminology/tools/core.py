"""Core terminology tools: status, search, lookup and validate.

Every tool takes a ``system`` argument naming the code system -- a canonical
URI (``http://snomed.info/sct``), an alias (``SNOMEDCT``, ``ICD-11``), an OCL
``OWNER/SOURCE`` (``IHIMS/RecDD``) or a bare OCL source code -- and the
registry decides which server answers (see :mod:`..registry`).
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from ..exceptions import OCLError
from ..registry import get_registry
from ._util import as_json, backend_error


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def terminology_status(check_connection: bool = True) -> str:
        """Show the configured terminology servers and which code systems
        each one serves; optionally test that each is reachable.

        Call this first when troubleshooting, or to see whether SNOMED CT /
        ICD-11 are answered by Nepal OCL or by a dedicated server.

        Args:
            check_connection: contact each server (default true). False
                reports configuration and cache statistics only.
        """
        registry = get_registry()
        description = registry.describe()
        servers = []
        for backend in registry.backends:
            try:
                servers.append(await backend.status(check_connection))
            except OCLError as exc:
                servers.append({**backend.describe(), "status": f"Connection FAILED: {exc}"})
        return as_json({"default": description["default"],
                        "routes": description["routes"], "servers": servers})

    @mcp.tool()
    async def terminology_search(
        query: str,
        system: str = "",
        locale: str = "",
        include_retired: bool = False,
        limit: int = 25,
    ) -> str:
        """Find concepts by name, synonym, acronym or code, in any language.

        Matches preferred names, synonyms and codes, so 'Hypertension',
        'HTN', '38341003' and 'उच्च रक्तचाप' all work.

        Args:
            query: search text or code.
            system: code system to search, e.g. 'SNOMEDCT',
                'http://id.who.int/icd/release/11/mms', 'IHIMS/RecDD'. Blank
                searches every OCL source.
            locale: optional language filter, e.g. 'en' or 'ne' (Nepali).
            include_retired: include retired / inactive concepts.
            limit: maximum concepts to return.
        """
        backend, ref = get_registry().resolve(system)
        try:
            result = await backend.search(
                ref, query, locale=locale, include_retired=include_retired, limit=limit
            )
        except OCLError as exc:
            return backend_error(backend.name, exc)
        return as_json({"query": query, "system": ref.label, "server": backend.name, **result})

    @mcp.tool()
    async def terminology_lookup(
        system: str,
        code: str,
        include_mappings: bool = False,
        include_versions: bool = False,
    ) -> str:
        """Get one concept by its exact code: names, synonyms, descriptions.

        Args:
            system: the concept's code system, e.g. 'SNOMEDCT' or
                'IHIMS/LOCALDX'.
            code: the concept code, e.g. '840720007'.
            include_mappings: also return mappings to and from this concept.
            include_versions: also return the concept's version history.
        """
        backend, ref = get_registry().resolve(system)
        try:
            concept = await backend.lookup(
                ref, code, include_mappings=include_mappings,
                include_versions=include_versions,
            )
        except OCLError as exc:
            return backend_error(backend.name, exc)
        return as_json({"system": ref.label, "server": backend.name, **concept})

    @mcp.tool()
    async def terminology_validate(system: str, code: str, display: str = "") -> str:
        """Check that a code exists in a code system, is active, and (if a
        display is given) that the display text matches.

        Returns ``valid`` plus a ``status`` of valid / invalid-code /
        retired / display-mismatch.

        Args:
            system: the code system, e.g. 'SNOMEDCT'.
            code: the code to check.
            display: optional display text to compare with the concept's names.
        """
        backend, ref = get_registry().resolve(system)
        try:
            result = await backend.validate(ref, code, display)
        except OCLError as exc:
            return backend_error(backend.name, exc)
        return as_json({"system": ref.label, "server": backend.name, **result})
