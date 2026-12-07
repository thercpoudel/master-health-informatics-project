"""OCL (Open Concept Lab) backend: Nepal's national terminology service.

Wraps the existing :class:`..client.OCLClient`. The client is fetched on every
call (not captured) so tests and the evaluation harness can swap the
singleton. Request shapes are unchanged from the per-endpoint tools this
backend replaces: source-scoped searches hit the source's own concepts
endpoint, translations walk the ``/mappings/`` graph in both directions.
"""

from __future__ import annotations

from typing import Any

from ..client import OCLClient, get_client, require_safe_segment
from ..exceptions import OCLError, OCLNotFoundError
from ..models import summarize_concept, summarize_concept_detail, summarize_mapping
from ..systems import SystemRef

# Map types usable as a cross-terminology translation.
TRANSLATABLE = {"SAME-AS", "SAME AS", "EQUIVALENT", "NARROWER-THAN", "BROADER-THAN"}
_PARENT = ("BROADER-THAN", "IS-A", "PARENT")
_CHILD = ("NARROWER-THAN", "HAS-CHILD", "CHILD")


def _filter_map_types(
    mappings: list[dict[str, Any]], types: tuple[str, ...]
) -> list[dict[str, Any]]:
    wanted = {t.upper() for t in types}
    return [m for m in mappings if (m.get("map_type") or "").upper() in wanted]


class OCLBackend:
    kind = "ocl"

    def __init__(self, name: str = "ocl") -> None:
        self.name = name
        self._owners: dict[str, str | None] = {}

    @property
    def client(self) -> OCLClient:
        return get_client()

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "type": self.kind,
                "base_url": self.client.settings.api_base}

    # ------------------------------------------------------------------ #
    # Path helpers
    # ------------------------------------------------------------------ #
    async def owner_of(self, system: SystemRef) -> str:
        """The OCL owner of ``system``, discovered from /sources/ if not given."""
        source = require_safe_segment(system.ocl_source, "source")
        if system.ocl_owner:
            return require_safe_segment(system.ocl_owner, "owner")
        if source not in self._owners:
            items, _ = await self.client.paginate(
                "/sources/", params={"q": source}, max_records=50
            )
            match = next(
                (s for s in items
                 if str(s.get("id") or s.get("short_code") or "").upper() == source.upper()),
                None,
            )
            self._owners[source] = str(match["owner"]) if match and match.get("owner") else None
        owner = self._owners[source]
        if owner is None:
            raise OCLNotFoundError(f"Source '{source}' not found on OCL.")
        return require_safe_segment(owner, "owner")

    async def concept_path(self, system: SystemRef, code: str) -> str:
        owner = await self.owner_of(system)
        require_safe_segment(code, "code")
        return f"/orgs/{owner}/sources/{system.ocl_source}/concepts/{code}/"

    @staticmethod
    def _require_source(system: SystemRef) -> str:
        if not system.ocl_source:
            raise OCLNotFoundError(
                f"Code system '{system.raw}' has no OCL source. Use an OCL source "
                "code (e.g. 'SNOMEDCT') or set INTEROP_CODE_SYSTEMS."
            )
        return require_safe_segment(system.ocl_source, "source")

    # ------------------------------------------------------------------ #
    # Operations
    # ------------------------------------------------------------------ #
    async def status(self, check: bool = True) -> dict[str, Any]:
        client = self.client
        s = client.settings
        out: dict[str, Any] = {
            **self.describe(),
            "authenticated": s.uses_token,
            "verify_ssl": s.verify_ssl,
            "request_timeout_seconds": s.timeout,
            "max_retries": s.max_retries,
            "cache": client.cache.stats(),
        }
        if not check:
            return out
        try:
            response = await client._request("GET", "/orgs/", params={"limit": 1})
            client._raise_for_status(response)
        except OCLError as exc:
            out["status"] = f"Connection FAILED: {exc}"
            return out
        h = response.headers
        out.update({
            "status": "Connection OK",
            "organizations_found": h.get("num_found"),
            "ocl_api_version": h.get("X-OCL-API-VERSION"),
            "server": h.get("Server"),
        })
        return out

    async def search(
        self, system: SystemRef, query: str, *, locale: str = "",
        include_retired: bool = False, limit: int = 25,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {"q": query, "verbose": "true"}
        if locale:
            params["locale"] = locale
        if include_retired:
            params["includeRetired"] = "true"
        if system.ocl_owner and system.ocl_source:
            owner = require_safe_segment(system.ocl_owner, "owner")
            source = require_safe_segment(system.ocl_source, "source")
            path = f"/orgs/{owner}/sources/{source}/concepts/"
            concepts, meta = await self.client.paginate(path, params=params, max_records=limit)
        elif system.ocl_source:
            # Owner-agnostic: global search, then keep only the wanted source.
            concepts, meta = await self.client.paginate(
                "/concepts/", params=params, max_records=limit * 4
            )
            wanted = system.ocl_source.upper()
            concepts = [c for c in concepts if (c.get("source") or "").upper() == wanted][:limit]
            meta = {**meta, "num_found": None}
        else:
            concepts, meta = await self.client.paginate(
                "/concepts/", params=params, max_records=limit
            )
        return {
            "total_found": meta.get("num_found"),
            "returned": len(concepts),
            "concepts": [summarize_concept(c) for c in concepts],
        }

    async def lookup(
        self, system: SystemRef, code: str, *, include_mappings: bool = False,
        include_versions: bool = False,
    ) -> dict[str, Any]:
        self._require_source(system)
        path = await self.concept_path(system, code)
        params = (
            {"includeMappings": "true", "includeInverseMappings": "true"}
            if include_mappings else None
        )
        concept = await self.client.get(path, params=params)
        out = summarize_concept_detail(concept)
        if include_versions:
            versions, _ = await self.client.get_list(f"{path}versions/")
            out["versions"] = [
                {
                    "version": v.get("version"),
                    "is_latest_version": v.get("is_latest_version"),
                    "update_comment": v.get("update_comment"),
                    "version_created_on": v.get("version_created_on"),
                    "version_created_by": v.get("version_created_by"),
                    "version_url": v.get("version_url"),
                }
                for v in versions
            ]
        return out

    async def validate(
        self, system: SystemRef, code: str, display: str = "",
    ) -> dict[str, Any]:
        source = self._require_source(system)
        try:
            path = await self.concept_path(system, code)
            concept = await self.client.get(path)
        except OCLNotFoundError:
            return {"valid": False, "status": "invalid-code", "source": source,
                    "code": code, "reason": "Code not found in source."}
        names = {str(n.get("name", "")).strip().lower()
                 for n in concept.get("names") or []}
        names.add(str(concept.get("display_name") or "").strip().lower())
        if concept.get("retired"):
            status = "retired"
        elif display and display.strip().lower() not in names:
            status = "display-mismatch"
        else:
            status = "valid"
        return {
            "valid": status != "invalid-code",
            "status": status,
            "source": source,
            "code": code,
            "display_name": concept.get("display_name"),
            "retired": concept.get("retired"),
            "concept_class": concept.get("concept_class"),
        }

    async def mappings(
        self, params: dict[str, Any], limit: int
    ) -> list[dict[str, Any]]:
        items, _ = await self.client.paginate("/mappings/", params=params, max_records=limit)
        return items

    async def translate(
        self, system: SystemRef, code: str, target: SystemRef, limit: int = 25,
    ) -> list[dict[str, Any]]:
        source = self._require_source(system)
        require_safe_segment(code, "code")
        to_source = require_safe_segment(target.ocl_source, "to_source") if target.ocl_source else ""
        forward: dict[str, Any] = {"fromConcept": code, "fromConceptSource": source}
        inverse: dict[str, Any] = {"toConcept": code, "toConceptSource": source}
        if to_source:
            forward["toConceptSource"] = to_source
            inverse["fromConceptSource"] = to_source
        found = await self.mappings(forward, limit) + await self.mappings(inverse, limit)
        return [
            {**summarize_mapping(m), "to_system": target.uri}
            for m in found
            if (m.get("map_type") or "").upper() in TRANSLATABLE
        ]

    async def relations(
        self, system: SystemRef, code: str, *, relationship: str = "all",
        map_type: str = "", direction: str = "from", limit: int = 50,
    ) -> dict[str, Any]:
        source = self._require_source(system)
        require_safe_segment(code, "code")
        frm = {"fromConcept": code, "fromConceptSource": source}
        to = {"toConcept": code, "toConceptSource": source}
        if relationship == "parents":
            direct = await self.mappings(frm, limit)
            return {"parents": [summarize_mapping(m) for m in _filter_map_types(direct, _PARENT)]}
        if relationship == "children":
            direct = await self.mappings(frm, limit)
            inverse = await self.mappings(to, limit)
            children = _filter_map_types(direct, _CHILD) + _filter_map_types(inverse, _PARENT)
            return {"children": [summarize_mapping(m) for m in children]}
        extra = {"mapType": map_type} if map_type else {}
        found: list[dict[str, Any]] = []
        if direction in ("from", "both"):
            found += await self.mappings({**extra, **frm}, limit)
        if direction in ("to", "both"):
            found += await self.mappings({**extra, **to}, limit)
        grouped: dict[str, list[dict[str, Any]]] = {}
        for m in found[:limit]:
            grouped.setdefault(m.get("map_type") or "UNKNOWN", []).append(summarize_mapping(m))
        return {"direction": direction, "by_relationship": grouped}
