"""Validate the codings inside a FHIR resource against OCL terminology.

FHIR identifies a code system by canonical URI (``http://snomed.info/sct``);
OCL identifies it by owner + source short code (``IHIMS/SNOMEDCT``). This
module bridges the two: it walks any FHIR resource, collects every
``Coding``, maps its ``system`` to an OCL source, checks the code exists and
is not retired, compares the display text, and optionally finds
translations into a target system through the OCL mapping graph. The result
is a FHIR ``OperationOutcome`` with a FHIRPath-style ``expression`` per
issue, so it can be consumed by any FHIR tooling.

The URI -> source table is configurable with ``INTEROP_CODE_SYSTEMS`` (JSON
object of ``{"<uri>": "<SOURCE>" | "<OWNER>/<SOURCE>"}``). When no owner is
given it is discovered by searching OCL sources once and cached. The default
source short codes match those referenced elsewhere in this connector and
must be confirmed against the target OCL deployment.

When a terminology registry is supplied, a coding whose system is routed to
another server (e.g. SNOMED CT on Snowstorm, ICD-11 on the WHO ICD-API) is
checked there with FHIR ``$validate-code`` / ``$translate`` instead of OCL.
"""

from __future__ import annotations

from typing import Any

from ..terminology.backends.ocl import TRANSLATABLE as _TRANSLATABLE
from ..terminology.client import OCLClient, require_safe_segment
from ..terminology.exceptions import OCLError, OCLNotFoundError
from ..terminology.registry import TerminologyRegistry
from ..terminology.systems import DEFAULT_CODE_SYSTEMS, code_system_map

__all__ = ["DEFAULT_CODE_SYSTEMS", "code_system_map", "extract_codings",
           "validate_resource_codings", "to_operation_outcome"]


def extract_codings(node: Any, path: str = "") -> list[dict[str, Any]]:
    """Every ``{system, code}`` object found under a ``coding`` array, with
    its location as a FHIRPath-like expression, e.g.
    ``Condition.code.coding[0]``."""
    found: list[dict[str, Any]] = []
    if isinstance(node, dict):
        root = path or node.get("resourceType", "Resource")
        for key, value in node.items():
            child = f"{root}.{key}"
            if key == "coding" and isinstance(value, list):
                for i, c in enumerate(value):
                    if isinstance(c, dict) and c.get("code"):
                        found.append({
                            "expression": f"{child}[{i}]",
                            "system": c.get("system"),
                            "code": str(c.get("code")),
                            "display": c.get("display"),
                        })
            else:
                found.extend(extract_codings(value, child))
    elif isinstance(node, list):
        for i, item in enumerate(node):
            found.extend(extract_codings(item, f"{path}[{i}]"))
    return found


class CodingValidator:
    def __init__(
        self, client: OCLClient, systems: dict[str, str] | None = None,
        registry: TerminologyRegistry | None = None,
    ) -> None:
        self.client = client
        self.systems = systems if systems is not None else code_system_map()
        self.registry = registry
        self._owners: dict[str, tuple[str, str] | None] = {}

    async def _check_external(
        self, backend: Any, coding: dict[str, Any], target_system: str
    ) -> dict[str, Any]:
        """Check a coding on a non-OCL server with $validate-code / $translate."""
        assert self.registry is not None
        ref = self.registry.parse(coding.get("system") or "")
        out = {**coding, "status": None, "terminology_server": backend.name,
               "translations": []}
        result = await backend.validate(ref, coding["code"], coding.get("display") or "")
        out["status"] = result["status"]
        out["server_display"] = result.get("display_name")
        if target_system and result["valid"]:
            _, target = self.registry.resolve(target_system)
            out["translations"] = [
                {"system": m.get("to_system") or target_system, "code": m.get("to_concept_code"),
                 "display": m.get("to_concept_name"), "map_type": m.get("map_type")}
                for m in await backend.translate(ref, coding["code"], target, 25)
            ]
        return out

    def source_for(self, system: str | None) -> str | None:
        return self.systems.get(system or "")

    async def _owner(self, spec: str) -> tuple[str, str] | None:
        """Resolve 'OWNER/SOURCE' or 'SOURCE' to (owner_kind/owner, source)."""
        if spec in self._owners:
            return self._owners[spec]
        if "/" in spec:
            owner, source = spec.split("/", 1)
            result = (f"orgs/{require_safe_segment(owner, 'owner')}",
                      require_safe_segment(source, "source"))
        else:
            require_safe_segment(spec, "source")
            items, _ = await self.client.paginate(
                "/sources/", params={"q": spec}, max_records=50
            )
            match = next(
                (s for s in items
                 if str(s.get("id") or s.get("short_code") or "").upper() == spec.upper()),
                None,
            )
            if match is None:
                result = None
            else:
                kind = "users" if (match.get("owner_type") or "").lower() == "user" else "orgs"
                owner = require_safe_segment(str(match.get("owner")), "owner")
                result = (f"{kind}/{owner}", str(match.get("id") or spec))
        self._owners[spec] = result
        return result

    async def check(self, coding: dict[str, Any], target_system: str = "") -> dict[str, Any]:
        if self.registry is not None and coding.get("system"):
            backend, _ = self.registry.resolve(coding["system"])
            if backend is not self.registry.ocl:
                return await self._check_external(backend, coding, target_system)
        out = {**coding, "status": None, "ocl_source": None, "translations": []}
        spec = self.source_for(coding.get("system"))
        if spec is None:
            out["status"] = "unmapped-system"
            return out
        owner = await self._owner(spec)
        if owner is None:
            out["status"] = "source-not-found"
            out["ocl_source"] = spec
            return out
        path_owner, source = owner
        out["ocl_source"] = f"{path_owner}/sources/{source}"
        try:
            require_safe_segment(coding["code"], "code")
            concept = await self.client.get(
                f"/{path_owner}/sources/{source}/concepts/{coding['code']}/"
            )
        except OCLNotFoundError:
            out["status"] = "invalid-code"
            return out
        out["ocl_display"] = concept.get("display_name")
        names = {str(n.get("name", "")).strip().lower()
                 for n in concept.get("names") or []} | {
            str(concept.get("display_name") or "").strip().lower()}
        if concept.get("retired"):
            out["status"] = "retired"
        elif coding.get("display") and coding["display"].strip().lower() not in names:
            out["status"] = "display-mismatch"
        else:
            out["status"] = "valid"

        target = self.source_for(target_system) if target_system else None
        if target_system and target:
            target_owner = await self._owner(target)
            target_source = target_owner[1] if target_owner else target.split("/")[-1]
            items, _ = await self.client.paginate(
                "/mappings/",
                params={"fromConcept": coding["code"], "fromConceptSource": source,
                        "toConceptSource": target_source},
                max_records=25,
            )
            out["translations"] = [
                {"system": target_system, "code": m.get("to_concept_code"),
                 "display": m.get("to_concept_name"), "map_type": m.get("map_type")}
                for m in items if (m.get("map_type") or "").upper() in _TRANSLATABLE
            ]
        return out


_SEVERITY = {
    "valid": ("information", "informational"),
    "display-mismatch": ("warning", "code-invalid"),
    "retired": ("warning", "business-rule"),
    "invalid-code": ("error", "code-invalid"),
    "unmapped-system": ("warning", "not-supported"),
    "source-not-found": ("error", "not-found"),
    "ocl-error": ("error", "exception"),
}


def to_operation_outcome(results: list[dict[str, Any]]) -> dict[str, Any]:
    issues = []
    for r in results:
        severity, code = _SEVERITY.get(r["status"], ("error", "exception"))
        detail = f"{r['system']}|{r['code']}: {r['status']}"
        if r["status"] == "display-mismatch":
            server = r.get("terminology_server", "OCL")
            shown = r.get("server_display") or r.get("ocl_display")
            detail += f" (resource says '{r['display']}', {server} says '{shown}')"
        if r.get("error"):
            detail += f" ({r['error']})"
        issues.append({"severity": severity, "code": code, "diagnostics": detail,
                       "expression": [r["expression"]]})
    if not issues:
        issues.append({"severity": "information", "code": "informational",
                       "diagnostics": "No codings found in the resource."})
    return {"resourceType": "OperationOutcome", "issue": issues}


async def validate_resource_codings(
    resource: dict[str, Any], client: OCLClient, target_system: str = "",
    systems: dict[str, str] | None = None, registry: TerminologyRegistry | None = None,
) -> dict[str, Any]:
    validator = CodingValidator(client, systems, registry)
    results = []
    for coding in extract_codings(resource):
        try:
            results.append(await validator.check(coding, target_system))
        except OCLError as exc:
            results.append({**coding, "status": "ocl-error", "error": str(exc),
                            "translations": []})
    summary: dict[str, int] = {}
    for r in results:
        summary[r["status"]] = summary.get(r["status"], 0) + 1
    return {
        "resource": f"{resource.get('resourceType')}/{resource.get('id', '(no id)')}",
        "summary": summary,
        "codings": results,
        "operationOutcome": to_operation_outcome(results),
    }
