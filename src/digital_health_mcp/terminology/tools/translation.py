"""Translation tools: move a code or concept from one terminology to another.

Translation is the practical goal behind mappings: given a code in source A
(e.g. a local Nepal dictionary), find the corresponding code in source B (e.g.
SNOMED CT or ICD-11). These tools use OCL's mapping graph, checking both
mapping directions, and fall back to a name-based candidate search when no
explicit mapping exists.
"""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from ..client import OCLClient, get_client, require_safe_segment
from ..exceptions import OCLError
from ..models import summarize_mapping
from ._util import as_json, error_text

# Map types that represent a usable cross-terminology translation.
_TRANSLATABLE = {"SAME-AS", "SAME AS", "EQUIVALENT", "NARROWER-THAN", "BROADER-THAN"}


async def _mappings_between(
    client: OCLClient,
    from_source: str,
    code: str,
    to_source: str,
    limit: int,
) -> list[dict[str, Any]]:
    """Collect mappings linking ``from_source:code`` to ``to_source`` either way."""
    forward_params: dict[str, Any] = {
        "fromConcept": code,
        "fromConceptSource": from_source,
    }
    if to_source:
        forward_params["toConceptSource"] = to_source
    forward, _ = await client.paginate(
        "/mappings/", params=forward_params, max_records=limit
    )

    inverse_params: dict[str, Any] = {
        "toConcept": code,
        "toConceptSource": from_source,
    }
    if to_source:
        inverse_params["fromConceptSource"] = to_source
    inverse, _ = await client.paginate(
        "/mappings/", params=inverse_params, max_records=limit
    )
    return forward + inverse


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def translate_code(
        from_source: str,
        code: str,
        to_source: str = "",
        limit: int = 25,
    ) -> str:
        """Translate a code to equivalent codes in another terminology.

        Uses the OCL mapping graph (both directions). Returns the target codes
        with their relationship type, so the model can distinguish exact
        (SAME-AS) from broader/narrower matches.

        Args:
            from_source: source short code of the code you have, e.g. 'RecDD'.
            code: the code to translate, e.g. '263495000'.
            to_source: target terminology short code, e.g. 'SNOMEDCT', 'ICD11'.
                Leave blank to return translations into any terminology.
            limit: maximum number of candidate mappings to return.
        """
        require_safe_segment(from_source, "from_source")
        require_safe_segment(code, "code")
        if to_source:
            require_safe_segment(to_source, "to_source")
        try:
            mappings = await _mappings_between(
                get_client(), from_source, code, to_source, limit
            )
        except OCLError as exc:
            return error_text(exc)
        translations = [
            summarize_mapping(m)
            for m in mappings
            if (m.get("map_type") or "").upper() in _TRANSLATABLE
        ]
        return as_json(
            {
                "from": {"source": from_source, "code": code},
                "to_source": to_source or "any",
                "translation_count": len(translations),
                "translations": translations,
                "note": (
                    "Empty translation_count means no explicit mapping exists; "
                    "try translate_concept for a name-based candidate search."
                ) if not translations else None,
            }
        )

    @mcp.tool()
    async def translate_concept(
        from_source: str,
        code: str,
        to_source: str,
        limit: int = 25,
    ) -> str:
        """Translate a concept to a target terminology, with a name fallback.

        First tries explicit mappings (like ``translate_code``). If none exist,
        it fetches the concept's display name and searches the target source
        for name-based candidates, returning them clearly flagged as
        unverified suggestions rather than confirmed mappings.

        Args:
            from_source: source short code of the concept you have.
            code: the concept code.
            to_source: target terminology short code.
            limit: maximum number of results per strategy.
        """
        require_safe_segment(from_source, "from_source")
        require_safe_segment(code, "code")
        require_safe_segment(to_source, "to_source")
        client = get_client()
        try:
            mappings = await _mappings_between(
                client, from_source, code, to_source, limit
            )
        except OCLError as exc:
            return error_text(exc)
        confirmed = [
            summarize_mapping(m)
            for m in mappings
            if (m.get("map_type") or "").upper() in _TRANSLATABLE
        ]
        if confirmed:
            return as_json(
                {
                    "from": {"source": from_source, "code": code},
                    "to_source": to_source,
                    "method": "mapping",
                    "confirmed_translations": confirmed,
                }
            )

        # Fallback: resolve the source concept's name (owner-agnostic, via the
        # global concept search matching code + source), then search the target.
        candidates: list[dict[str, Any]] = []
        display_name: str | None = None
        try:
            by_code, _ = await client.paginate(
                "/concepts/", params={"q": code}, max_records=20
            )
        except OCLError:
            by_code = []
        for c in by_code:
            if c.get("id") == code and (c.get("source") or "").upper() == from_source.upper():
                display_name = c.get("display_name")
                break
        if display_name:
            try:
                items, _ = await client.paginate(
                    "/concepts/",
                    params={"q": display_name, "verbose": "false"},
                    max_records=limit,
                )
                candidates = [
                    {
                        "id": c.get("id"),
                        "display_name": c.get("display_name"),
                        "source": c.get("source"),
                        "url": c.get("url"),
                    }
                    for c in items
                    if (c.get("source") or "").upper() == to_source.upper()
                ]
            except OCLError:
                candidates = []
        return as_json(
            {
                "from": {"source": from_source, "code": code, "name": display_name},
                "to_source": to_source,
                "method": "name-fallback",
                "confirmed_translations": [],
                "unverified_candidates": candidates,
                "note": (
                    "No explicit OCL mapping exists. These candidates match by "
                    "name only and must be confirmed by a human or by AI "
                    "semantic review before use."
                ),
            }
        )
