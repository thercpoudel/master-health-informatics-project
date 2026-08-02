"""Validation tools: confirm that codes, concepts and mappings exist.

These are read-only checks against the live OCL server -- they never create or
modify anything. They are the terminology equivalent of a FHIR
``$validate-code`` and are handy before relying on a code in downstream data.
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from ..client import get_client, require_safe_segment
from ..exceptions import OCLError, OCLNotFoundError
from ..models import summarize_concept_detail
from ._util import as_json, error_text, owner_kind


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def validate_code(
        owner: str, source: str, code: str, owner_type: str = "Organization"
    ) -> str:
        """Validate that a code exists in a source and return its status.

        Args:
            owner: owning organization id, e.g. 'IHIMS'.
            source: source short code, e.g. 'SNOMEDCT'.
            code: the code to validate.
            owner_type: 'Organization' (default) or 'User'.
        """
        require_safe_segment(owner, "owner")
        require_safe_segment(source, "source")
        require_safe_segment(code, "code")
        kind = owner_kind(owner_type)
        try:
            concept = await get_client().get(
                f"/{kind}/{owner}/sources/{source}/concepts/{code}/"
            )
        except OCLNotFoundError:
            return as_json(
                {
                    "valid": False,
                    "source": source,
                    "code": code,
                    "reason": "Code not found in source.",
                }
            )
        except OCLError as exc:
            return error_text(exc)
        return as_json(
            {
                "valid": True,
                "source": source,
                "code": code,
                "display_name": concept.get("display_name"),
                "retired": concept.get("retired"),
                "concept_class": concept.get("concept_class"),
            }
        )

    @mcp.tool()
    async def concept_exists(
        owner: str, source: str, code: str, owner_type: str = "Organization"
    ) -> str:
        """Return whether a concept exists (boolean check).

        A lightweight yes/no wrapper over ``validate_code`` for guard clauses.

        Args:
            owner: owning organization id.
            source: source short code.
            code: the concept code.
            owner_type: 'Organization' (default) or 'User'.
        """
        require_safe_segment(owner, "owner")
        require_safe_segment(source, "source")
        require_safe_segment(code, "code")
        kind = owner_kind(owner_type)
        try:
            await get_client().get(
                f"/{kind}/{owner}/sources/{source}/concepts/{code}/"
            )
        except OCLNotFoundError:
            return as_json({"exists": False, "source": source, "code": code})
        except OCLError as exc:
            return error_text(exc)
        return as_json({"exists": True, "source": source, "code": code})

    @mcp.tool()
    async def validate_mapping(
        from_source: str,
        from_code: str,
        to_source: str,
        to_code: str,
        map_type: str = "",
    ) -> str:
        """Check whether a mapping exists between two concepts.

        Confirms both endpoints resolve and looks for a mapping linking them
        (optionally of a specific ``map_type``).

        Args:
            from_source: source short code of the from-concept.
            from_code: code of the from-concept.
            to_source: source short code of the to-concept.
            to_code: code of the to-concept.
            map_type: optional map type to require, e.g. 'SAME-AS'.
        """
        require_safe_segment(from_source, "from_source")
        require_safe_segment(from_code, "from_code")
        require_safe_segment(to_source, "to_source")
        require_safe_segment(to_code, "to_code")
        params = {
            "fromConcept": from_code,
            "fromConceptSource": from_source,
            "toConcept": to_code,
            "toConceptSource": to_source,
        }
        if map_type:
            params["mapType"] = map_type
        try:
            items, _ = await get_client().paginate(
                "/mappings/", params=params, max_records=25
            )
        except OCLError as exc:
            return error_text(exc)
        return as_json(
            {
                "mapping_exists": bool(items),
                "from": {"source": from_source, "code": from_code},
                "to": {"source": to_source, "code": to_code},
                "map_types_found": sorted(
                    {m.get("map_type") for m in items if m.get("map_type")}
                ),
                "match_count": len(items),
            }
        )


# Re-exported so translation tools can reuse the concept summariser without a
# circular import through the tools package.
__all__ = ["register", "summarize_concept_detail"]
