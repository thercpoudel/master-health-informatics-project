"""Mapping tools: translate between code systems, walk relationships, and
gather the evidence to judge whether two concepts are equivalent.

Translation can cross servers. The source system's server is asked first
(OCL's mapping graph, or FHIR ``ConceptMap/$translate``); if that server is
not OCL and finds nothing, the OCL mapping graph is tried too, since Nepal's
national maps live there. Failing both, a name-based search of the target
system returns clearly flagged, unverified candidates.
"""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from ..backends.base import RELATIONSHIPS
from ..exceptions import OCLError
from ..registry import get_registry
from ._util import as_json, backend_error, confidence_band, similarity


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    async def terminology_translate(
        system: str,
        code: str,
        target_system: str = "",
        name_fallback: bool = True,
        limit: int = 25,
    ) -> str:
        """Translate a code into equivalent codes in another code system,
        e.g. a Nepal dictionary code or SNOMED CT into ICD-11.

        Returns explicit mappings with their relationship (SAME-AS vs
        BROADER/NARROWER). If none exist and ``name_fallback`` is on, it
        searches the target system by the concept's name and returns those
        as unverified candidates that must be reviewed before use.

        Args:
            system: the code system of the code you have, e.g. 'SNOMEDCT'.
            code: the code to translate, e.g. '44054006'.
            target_system: the system to translate into, e.g. 'ICD11'.
                Blank returns translations into any system.
            name_fallback: search the target by name when no mapping exists.
            limit: maximum translations to return.
        """
        registry = get_registry()
        backend, ref = registry.resolve(system)
        _, target = registry.resolve(target_system)
        attempts = [backend]
        if backend is not registry.ocl and ref.ocl_source:
            attempts.append(registry.ocl)
        translations: list[dict[str, Any]] = []
        errors: dict[str, str] = {}
        answered_by = None
        for candidate in attempts:
            try:
                translations = await candidate.translate(ref, code, target, limit)
            except OCLError as exc:
                errors[candidate.name] = backend_error(candidate.name, exc)
                continue
            if translations:
                answered_by = candidate.name
                break
        out: dict[str, Any] = {
            "from": {"system": ref.label, "code": code},
            "target_system": target.label,
            "method": "mapping" if translations else "none",
            "server": answered_by,
            "translation_count": len(translations),
            "translations": translations,
        }
        if not translations and name_fallback and target_system:
            out.update(await _name_fallback(registry, backend, ref, code, target_system, limit))
        if errors:
            out["errors"] = errors
        return as_json(out)

    @mcp.tool()
    async def terminology_relations(
        system: str,
        code: str,
        relationship: str = "all",
        map_type: str = "",
        direction: str = "from",
        limit: int = 50,
    ) -> str:
        """Find a concept's parents, children or all related concepts.

        Args:
            system: the concept's code system.
            code: the concept code.
            relationship: 'parents' (broader / IS-A), 'children' (narrower),
                or 'all' (every mapping, grouped by map type).
            map_type: with 'all', keep only this map type, e.g. 'SAME-AS'
                or 'CONCEPT-SET'.
            direction: with 'all' on OCL, 'from' (default), 'to' or 'both'.
            limit: maximum relationships to return.
        """
        if relationship not in RELATIONSHIPS:
            return as_json({"error": f"relationship must be one of {list(RELATIONSHIPS)}"})
        backend, ref = get_registry().resolve(system)
        try:
            result = await backend.relations(
                ref, code, relationship=relationship, map_type=map_type,
                direction=direction, limit=limit,
            )
        except OCLError as exc:
            return backend_error(backend.name, exc)
        return as_json({"concept": {"system": ref.label, "code": code},
                        "server": backend.name, **result})

    @mcp.tool()
    async def terminology_compare(
        system_a: str, code_a: str, system_b: str, code_b: str
    ) -> str:
        """Gather the evidence to judge whether two concepts mean the same
        thing: an explicit mapping between them (if any) and the lexical
        similarity of their names and synonyms.

        Use it to confirm a suggested mapping, or to explain why two codes
        are (or are not) equivalent.

        Args:
            system_a: code system of the first concept, e.g. 'SNOMEDCT'.
            code_a: the first concept's code.
            system_b: code system of the second concept, e.g. 'ICD11'.
            code_b: the second concept's code.
        """
        registry = get_registry()
        backend_a, ref_a = registry.resolve(system_a)
        backend_b, ref_b = registry.resolve(system_b)
        try:
            concept_a = await backend_a.lookup(ref_a, code_a)
            concept_b = await backend_b.lookup(ref_b, code_b)
        except OCLError as exc:
            return backend_error(f"{backend_a.name}/{backend_b.name}", exc)
        try:
            maps = await backend_a.translate(ref_a, code_a, ref_b, 50)
        except OCLError:
            maps = []
        linking = [m for m in maps if str(m.get("to_concept_code")) == code_b
                   or str(m.get("from_concept_code")) == code_b]
        map_types = sorted({m["map_type"] for m in linking if m.get("map_type")})
        names_a = [n.get("name") or "" for n in concept_a.get("names") or []]
        names_b = [n.get("name") or "" for n in concept_b.get("names") or []]
        score = max(
            [similarity(concept_a.get("display_name") or "", concept_b.get("display_name") or "")]
            + [similarity(x, y) for x in names_a for y in names_b],
            default=0.0,
        )
        return as_json({
            "concept_a": {"system": ref_a.label, "code": code_a,
                          "display_name": concept_a.get("display_name"), "names": names_a},
            "concept_b": {"system": ref_b.label, "code": code_b,
                          "display_name": concept_b.get("display_name"), "names": names_b},
            "mapping_exists": bool(linking),
            "relationship": map_types or None,
            "lexical_similarity": score,
            "confidence_band": "high" if linking else confidence_band(score),
            "explanation": (
                "An explicit mapping links these concepts."
                if linking else
                "No explicit mapping links these concepts; any equivalence is "
                "inferred from names only and must be reviewed."
            ),
        })


async def _name_fallback(registry, backend, ref, code, target_system, limit) -> dict[str, Any]:
    try:
        concept = await backend.lookup(ref, code)
    except OCLError:
        concept = {}
    name = concept.get("display_name")
    candidates: list[dict[str, Any]] = []
    if name:
        target_backend, target = registry.resolve(target_system)
        try:
            found = await target_backend.search(target, name, limit=limit)
            candidates = found.get("concepts") or []
        except OCLError:
            candidates = []
    return {
        "method": "name-fallback",
        "from_name": name,
        "unverified_candidates": candidates,
        "note": (
            "No explicit mapping exists. These candidates match by name only "
            "and must be confirmed (e.g. with terminology_compare) before use."
        ),
    }
