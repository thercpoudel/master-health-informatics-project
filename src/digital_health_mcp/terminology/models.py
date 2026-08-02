"""Lightweight typed views and normalisers for OCL objects.

The raw OCL API returns verbose objects with many internal fields (uuids,
checksums, version bookkeeping). These helpers project them down to compact,
stable dictionaries that are cheap for a language model to read and reason
over, while keeping the identifying URLs needed to drill down further.

Nothing here mutates the source data; each ``summarize_*`` function takes a raw
dict and returns a new dict. Missing keys degrade gracefully to ``None`` so a
partial response never raises.
"""

from __future__ import annotations

from typing import Any, TypedDict


class ConceptName(TypedDict, total=False):
    name: str
    locale: str | None
    locale_preferred: bool
    name_type: str | None


def _get(obj: dict[str, Any], *keys: str) -> Any:
    """Return the first present, non-null value among ``keys``."""
    for k in keys:
        if obj.get(k) is not None:
            return obj[k]
    return None


def summarize_org(org: dict[str, Any]) -> dict[str, Any]:
    """Compact view of an Organization."""
    return {
        "id": org.get("id"),
        "name": org.get("name"),
        "description": org.get("description"),
        "url": org.get("url"),
        "website": org.get("website"),
        "location": org.get("location"),
    }


def summarize_source(source: dict[str, Any]) -> dict[str, Any]:
    """Compact view of a Source (a terminology / code system)."""
    return {
        "id": _get(source, "id", "short_code"),
        "short_code": source.get("short_code"),
        "name": source.get("name"),
        "full_name": source.get("full_name"),
        "source_type": source.get("source_type"),
        "owner": source.get("owner"),
        "owner_type": source.get("owner_type"),
        "default_locale": source.get("default_locale"),
        "supported_locales": source.get("supported_locales"),
        "active_concepts": source.get("active_concepts"),
        "active_mappings": source.get("active_mappings"),
        "canonical_url": source.get("canonical_url"),
        "website": source.get("website"),
        "description": source.get("description"),
        "url": source.get("url"),
    }


def summarize_collection(coll: dict[str, Any]) -> dict[str, Any]:
    """Compact view of a Collection (a value set / curated concept set)."""
    return {
        "id": _get(coll, "id", "short_code"),
        "short_code": coll.get("short_code"),
        "name": coll.get("name"),
        "full_name": coll.get("full_name"),
        "collection_type": coll.get("collection_type"),
        "owner": coll.get("owner"),
        "owner_type": coll.get("owner_type"),
        "default_locale": coll.get("default_locale"),
        "supported_locales": coll.get("supported_locales"),
        "active_concepts": coll.get("active_concepts"),
        "active_mappings": coll.get("active_mappings"),
        "canonical_url": coll.get("canonical_url"),
        "description": coll.get("description"),
        "url": coll.get("url"),
    }


def summarize_concept(concept: dict[str, Any]) -> dict[str, Any]:
    """Compact view of a Concept as returned by list/search endpoints."""
    return {
        "id": concept.get("id"),
        "display_name": concept.get("display_name"),
        "display_locale": concept.get("display_locale"),
        "concept_class": concept.get("concept_class"),
        "datatype": concept.get("datatype"),
        "source": concept.get("source"),
        "owner": concept.get("owner"),
        "owner_type": concept.get("owner_type"),
        "external_id": concept.get("external_id"),
        "retired": concept.get("retired"),
        "url": concept.get("url"),
    }


def summarize_concept_detail(concept: dict[str, Any]) -> dict[str, Any]:
    """Fuller view of a single Concept, including names and mappings.

    Used by ``concept_details`` / ``lookup_concept`` where the caller has
    asked for one specific concept and wants its synonyms, descriptions and
    (optionally) attached mappings.
    """
    out = summarize_concept(concept)
    out["names"] = [
        {
            "name": n.get("name"),
            "locale": n.get("locale"),
            "locale_preferred": n.get("locale_preferred"),
            "name_type": n.get("name_type"),
        }
        for n in concept.get("names", []) or []
    ]
    out["descriptions"] = [
        {
            "description": d.get("description"),
            "locale": d.get("locale"),
            "locale_preferred": d.get("locale_preferred"),
        }
        for d in concept.get("descriptions", []) or []
    ]
    out["extras"] = concept.get("extras") or {}
    out["versions_url"] = concept.get("versions_url")
    mappings = concept.get("mappings")
    if mappings is not None:
        out["mappings"] = [summarize_mapping(m) for m in mappings]
    return out


def summarize_mapping(mapping: dict[str, Any]) -> dict[str, Any]:
    """Compact view of a Mapping (a relationship between two concepts)."""
    return {
        "id": mapping.get("id"),
        "map_type": mapping.get("map_type"),
        "retired": mapping.get("retired"),
        "from_source": _get(mapping, "from_source_name", "from_source_url"),
        "from_source_owner": mapping.get("from_source_owner"),
        "from_concept_code": mapping.get("from_concept_code"),
        "from_concept_name": _get(
            mapping, "from_concept_name_resolved", "from_concept_name"
        ),
        "from_concept_url": mapping.get("from_concept_url"),
        "to_source": _get(mapping, "to_source_name", "to_source_url"),
        "to_source_owner": mapping.get("to_source_owner"),
        "to_concept_code": mapping.get("to_concept_code"),
        "to_concept_name": _get(
            mapping, "to_concept_name_resolved", "to_concept_name"
        ),
        "to_concept_url": mapping.get("to_concept_url"),
        "url": mapping.get("url"),
    }
