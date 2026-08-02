"""Mapping tools: discover relationships between concepts.

A *mapping* links a from-concept to a to-concept with a ``map_type`` such as
``SAME-AS`` (equivalence), ``NARROWER-THAN`` / ``BROADER-THAN`` (hierarchy) or
``CONCEPT-SET`` (membership). These tools query OCL's ``/mappings/`` API with
the real filter parameters (``fromConcept``, ``fromConceptSource``,
``toConcept``, ``toConceptSource``, ``mapType``).
"""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from ..client import OCLClient, get_client, require_safe_segment
from ..exceptions import OCLError
from ..models import summarize_mapping
from ._util import as_json, error_text

# Common OCL map types grouped by the relationship they express.
_EQUIVALENCE = ("SAME-AS", "SAME AS", "EQUIVALENT", "NARROWER-THAN-OR-EQUAL")
_PARENT = ("BROADER-THAN", "IS-A", "PARENT")
_CHILD = ("NARROWER-THAN", "HAS-CHILD", "CHILD")


async def _query_mappings(
    client: OCLClient,
    params: dict[str, Any],
    limit: int,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    return await client.paginate("/mappings/", params=params, max_records=limit)


def _filter_map_types(mappings: list[dict[str, Any]], types: tuple[str, ...]) -> list[dict[str, Any]]:
    wanted = {t.upper() for t in types}
    return [m for m in mappings if (m.get("map_type") or "").upper() in wanted]


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def find_mapping(
        source: str,
        code: str,
        map_type: str = "",
        to_source: str = "",
        direction: str = "from",
        limit: int = 50,
    ) -> str:
        """Find mappings for a concept.

        Args:
            source: the concept's source short code, e.g. 'RecDD'.
            code: the concept code, e.g. '200430001'.
            map_type: optional map type filter, e.g. 'SAME-AS', 'CONCEPT-SET'.
            to_source: optional target source short code to constrain results.
            direction: 'from' (concept is the from-side, default), 'to'
                (concept is the target), or 'both'.
            limit: maximum number of mappings to return.
        """
        require_safe_segment(source, "source")
        require_safe_segment(code, "code")
        client = get_client()
        base: dict[str, Any] = {}
        if map_type:
            base["mapType"] = map_type
        if to_source:
            base["toConceptSource"] = to_source

        results: list[dict[str, Any]] = []
        try:
            if direction in ("from", "both"):
                params = {**base, "fromConcept": code, "fromConceptSource": source}
                items, _ = await _query_mappings(client, params, limit)
                results.extend(items)
            if direction in ("to", "both"):
                params = {**base, "toConcept": code, "toConceptSource": source}
                items, _ = await _query_mappings(client, params, limit)
                results.extend(items)
        except OCLError as exc:
            return error_text(exc)
        return as_json(
            {
                "concept": {"source": source, "code": code},
                "direction": direction,
                "returned": len(results),
                "mappings": [summarize_mapping(m) for m in results[:limit]],
            }
        )

    @mcp.tool()
    async def find_equivalent(
        source: str, code: str, to_source: str = "", limit: int = 50
    ) -> str:
        """Find equivalent concepts (SAME-AS mappings) in other terminologies.

        Args:
            source: the concept's source short code.
            code: the concept code.
            to_source: optional target source to constrain equivalents to
                (e.g. 'SNOMEDCT', 'ICD11').
            limit: maximum number of mappings to return.
        """
        require_safe_segment(source, "source")
        require_safe_segment(code, "code")
        params: dict[str, Any] = {
            "fromConcept": code,
            "fromConceptSource": source,
            "mapType": "SAME-AS",
        }
        if to_source:
            params["toConceptSource"] = to_source
        try:
            items, _ = await _query_mappings(get_client(), params, limit)
        except OCLError as exc:
            return error_text(exc)
        return as_json(
            {
                "concept": {"source": source, "code": code},
                "relationship": "SAME-AS",
                "returned": len(items),
                "equivalents": [summarize_mapping(m) for m in items],
            }
        )

    @mcp.tool()
    async def find_related(source: str, code: str, limit: int = 50) -> str:
        """Find all mappings related to a concept, grouped by relationship.

        Returns every mapping where the concept is the from-side, bucketed by
        map type so the model can see equivalents, parents, children and set
        memberships at a glance.

        Args:
            source: the concept's source short code.
            code: the concept code.
            limit: maximum number of mappings to inspect.
        """
        require_safe_segment(source, "source")
        require_safe_segment(code, "code")
        try:
            items, _ = await _query_mappings(
                get_client(),
                {"fromConcept": code, "fromConceptSource": source},
                limit,
            )
        except OCLError as exc:
            return error_text(exc)
        grouped: dict[str, list[dict[str, Any]]] = {}
        for m in items:
            grouped.setdefault(m.get("map_type") or "UNKNOWN", []).append(
                summarize_mapping(m)
            )
        return as_json(
            {
                "concept": {"source": source, "code": code},
                "returned": len(items),
                "by_relationship": grouped,
            }
        )

    @mcp.tool()
    async def find_parent(source: str, code: str, limit: int = 50) -> str:
        """Find parent / broader concepts of a concept.

        Looks for BROADER-THAN / IS-A style mappings from the concept.

        Args:
            source: the concept's source short code.
            code: the concept code.
            limit: maximum number of mappings to inspect.
        """
        require_safe_segment(source, "source")
        require_safe_segment(code, "code")
        try:
            items, _ = await _query_mappings(
                get_client(),
                {"fromConcept": code, "fromConceptSource": source},
                limit,
            )
        except OCLError as exc:
            return error_text(exc)
        parents = _filter_map_types(items, _PARENT)
        return as_json(
            {
                "concept": {"source": source, "code": code},
                "returned": len(parents),
                "parents": [summarize_mapping(m) for m in parents],
            }
        )

    @mcp.tool()
    async def find_children(source: str, code: str, limit: int = 50) -> str:
        """Find child / narrower concepts of a concept.

        Looks both for NARROWER-THAN mappings from the concept and BROADER-THAN
        mappings that point to it (inverse), covering either modelling style.

        Args:
            source: the concept's source short code.
            code: the concept code.
            limit: maximum number of mappings to inspect.
        """
        require_safe_segment(source, "source")
        require_safe_segment(code, "code")
        client = get_client()
        try:
            direct, _ = await _query_mappings(
                client, {"fromConcept": code, "fromConceptSource": source}, limit
            )
            inverse, _ = await _query_mappings(
                client, {"toConcept": code, "toConceptSource": source}, limit
            )
        except OCLError as exc:
            return error_text(exc)
        children = _filter_map_types(direct, _CHILD) + _filter_map_types(
            inverse, _PARENT
        )
        return as_json(
            {
                "concept": {"source": source, "code": code},
                "returned": len(children),
                "children": [summarize_mapping(m) for m in children],
            }
        )
