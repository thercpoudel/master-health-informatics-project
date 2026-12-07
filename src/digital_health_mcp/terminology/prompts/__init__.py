"""Reusable prompt workflows for the terminology connector."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP


def register(mcp: FastMCP) -> None:
    @mcp.prompt()
    def explore_terminology() -> str:
        """Guide the model through a first look at the OCL server."""
        return (
            "Give me an orientation of the Nepal OCL terminology server:\n"
            "1. Run terminology_status to see which servers answer which "
            "code systems and confirm they are reachable.\n"
            "2. Run terminology_browse kind='organizations' and summarise who "
            "publishes terminology.\n"
            "3. Run terminology_browse kind='sources' and group them by "
            "source_type (external standards like SNOMED CT / ICD-11 vs local "
            "dictionaries).\n"
            "4. Run terminology_browse kind='collections' for a sample of "
            "value sets.\n"
            "Summarise what terminologies are available and what they cover."
        )

    @mcp.prompt()
    def map_local_to_standard(local_term: str) -> str:
        """Map a local/free-text term to standard SNOMED CT / ICD-11 codes."""
        return (
            f"Map the term '{local_term}' to standard terminology:\n"
            "1. terminology_search to find how the term is represented.\n"
            "2. terminology_suggest to get SNOMED CT and ICD-11 candidates.\n"
            "3. For the best candidate, use terminology_lookup to confirm its "
            "definition and terminology_translate to see existing mappings.\n"
            "Report the recommended standard code(s), the relationship, a "
            "confidence assessment and your reasoning."
        )

    @mcp.prompt()
    def translate_between_systems(
        from_source: str, code: str, to_source: str
    ) -> str:
        """Translate a code from one terminology to another."""
        return (
            f"Translate code '{code}' from '{from_source}' to '{to_source}':\n"
            "1. terminology_lookup to confirm the source concept and its "
            "meaning.\n"
            "2. terminology_translate to find explicit mappings into the "
            "target (it falls back to name-based candidates).\n"
            "3. Use terminology_compare to assess each candidate.\n"
            "State the target code, the relationship (exact vs broader/"
            "narrower), and whether it is a confirmed mapping or a suggestion."
        )
