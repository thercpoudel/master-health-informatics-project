"""Policy decision point (component 2) and request-gate scope binding (3).

Policy is reviewable, version-controlled JSON (``default_policy.json``); its
SHA-256 is stamped on every audit record so a policy change is itself
attributable. The decision is made per invocation over four dimensions --
subject (roles), object (tool tier), scope (org unit / patient) and volume --
and every path that is not explicitly permitted denies, including any
exception raised while deciding (fail closed, SR-14).

Scope binding rewrites arguments rather than merely checking them where the
intent is unambiguous: ``USER_ORGUNIT`` becomes the acting user's org units
(the backend would otherwise resolve it against the service account), and an
unscoped FHIR search gets ``patient=`` / ``_id=`` bound to the user's
patients. Every rewrite is reported in ``Decision.bindings`` and audited.
"""

from __future__ import annotations

import copy
import hashlib
import json
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path
from typing import Any

from .consent import DENY as CONSENT_DENY
from .consent import ConsentContext, consent_subject, evaluate
from .fhir_scope import (
    PATIENT_COMPARTMENT_TYPES,
    patient_ids_in,
    patient_param_values,
    patient_refs_in,
    resource_in_scope,
    split_ids,
    unverifiable_patient_params,
)
from .identity import Identity

TIERS = ("probe", "T0", "T1", "T2", "T3")

PERMIT = "permit"
DENY = "deny"
APPROVAL = "approval_required"

_PATIENT_FIELDS_IN_PATCH = ("/subject", "/patient", "/beneficiary", "/individual", "/id")

OrgUnitPathResolver = Callable[[str], Awaitable[str | None]]
FhirFetcher = Callable[[str, str], Awaitable[dict[str, Any] | None]]
# Active Consent resources for a list of patient ids, in one round trip.
ConsentFetcher = Callable[[list[str]], Awaitable[list[dict[str, Any]]]]


class PolicyError(RuntimeError):
    """The policy document is malformed or internally inconsistent."""


class _Deny(Exception):
    def __init__(self, rule: str, reason: str) -> None:
        super().__init__(reason)
        self.rule = rule
        self.reason = reason


@dataclass(frozen=True)
class Policy:
    raw: dict[str, Any]
    version: str
    sha256: str
    source: str
    tool_tiers: dict[str, str]

    @classmethod
    def load(cls, path: Path | None = None) -> Policy:
        if path is None:
            text = (
                resources.files("digital_health_mcp.governance")
                .joinpath("default_policy.json")
                .read_text(encoding="utf-8")
            )
            source = "bundled:default_policy.json"
        else:
            text = Path(path).read_text(encoding="utf-8")
            source = str(path)
        try:
            data = json.loads(text)
        except ValueError as exc:
            raise PolicyError(f"Policy {source} is not valid JSON: {exc}") from exc
        return cls.from_dict(data, source=source, text=text)

    @classmethod
    def from_dict(
        cls, data: dict[str, Any], source: str = "<dict>", text: str | None = None
    ) -> Policy:
        if text is None:
            text = json.dumps(data, sort_keys=True)
        tool_tiers: dict[str, str] = {}
        for tier, tools in (data.get("tiers") or {}).items():
            if tier not in TIERS:
                raise PolicyError(f"Unknown tier '{tier}' in policy.")
            for tool in tools:
                if tool in tool_tiers:
                    raise PolicyError(f"Tool '{tool}' is assigned to two tiers.")
                tool_tiers[tool] = tier
        for name, role in (data.get("roles") or {}).items():
            unknown = set(role.get("tiers", [])) - set(TIERS)
            if unknown:
                raise PolicyError(f"Role '{name}' grants unknown tiers {unknown}.")
        purposes = data.get("purposes") or {}
        default = purposes.get("default")
        if default and default not in (purposes.get("definitions") or {}):
            raise PolicyError(f"Default purpose '{default}' is not defined.")
        consent = data.get("consent") or {}
        if consent.get("mode", "opt-out") not in ("opt-out", "opt-in"):
            raise PolicyError("consent.mode must be 'opt-out' or 'opt-in'.")
        unknown = set(consent.get("gated_tiers", [])) - set(TIERS)
        if unknown:
            raise PolicyError(f"consent.gated_tiers names unknown tiers {unknown}.")
        return cls(
            raw=data,
            version=str(data.get("version", "unversioned")),
            sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
            source=source,
            tool_tiers=tool_tiers,
        )

    # ------------------------------------------------------------------ #
    def section(self, name: str) -> dict[str, Any]:
        return self.raw.get(name) or {}

    def tier_of(self, tool: str) -> str | None:
        return self.tool_tiers.get(tool)

    @property
    def default_purpose(self) -> str | None:
        return self.section("purposes").get("default")

    def purpose_defined(self, purpose: str) -> bool:
        return purpose in (self.section("purposes").get("definitions") or {})

    def redactions(self, effective: Effective, purpose: str | None) -> dict[str, set[str]]:
        """Fields to remove, per resourceType ('*' = every type).

        Union of the role baseline and the purpose: a declared purpose can
        only ever remove more, never restore what a role withholds.
        """
        out: dict[str, set[str]] = {}

        def merge(spec: dict[str, list[str]]) -> None:
            for rtype, fields in (spec or {}).items():
                out.setdefault(rtype, set()).update(fields)

        roles = self.section("roles")
        for role in effective.roles:
            merge(roles.get(role, {}).get("redact"))
        definitions = self.section("purposes").get("definitions") or {}
        if purpose:
            merge(definitions.get(purpose, {}).get("redact"))
        return out

    def widens(self, effective: Effective, current: str | None, new: str) -> bool:
        """True if switching purpose ``current`` -> ``new`` would return a
        field that ``current`` withholds."""
        before = self.redactions(effective, current)
        after = self.redactions(effective, new)
        return any(fields - after.get(rtype, set()) for rtype, fields in before.items())


@dataclass
class Effective:
    """The acting user's authority after combining their policy roles."""

    roles: list[str]
    tiers: set[str]
    org_unit_scope: frozenset[str] | None  # None = unrestricted
    patient_scope: frozenset[str] | None  # None = unrestricted
    purposes: set[str]

    def role_granting(self, tier: str, policy: Policy) -> str | None:
        roles = policy.section("roles")
        for name in self.roles:
            if tier in roles[name].get("tiers", []):
                return name
        return None


@dataclass
class Decision:
    effect: str
    rule: str
    reason: str
    tier: str | None
    arguments: dict[str, Any]
    bindings: dict[str, Any] = field(default_factory=dict)
    approval_reasons: list[str] = field(default_factory=list)
    effective: Effective | None = None
    consent: dict[str, Any] | None = None
    patients: set[str] = field(default_factory=set)  # patients the request names


class PolicyDecisionPoint:
    def __init__(
        self,
        policy: Policy,
        *,
        read_only: bool = False,
        org_unit_path: OrgUnitPathResolver | None = None,
        fetch_fhir: FhirFetcher | None = None,
        fetch_consents: ConsentFetcher | None = None,
    ) -> None:
        self.policy = policy
        self.read_only = read_only
        self._org_unit_path = org_unit_path
        self._fetch_fhir = fetch_fhir
        self._fetch_consents = fetch_consents
        self._path_cache: dict[str, str | None] = {}

    # ------------------------------------------------------------------ #
    def effective(self, identity: Identity) -> Effective:
        roles_cfg = self.policy.section("roles")
        matched = sorted(r for r in identity.roles if r in roles_cfg)
        tiers: set[str] = set()
        purposes: set[str] = set()
        ou_any = pt_any = False
        for name in matched:
            cfg = roles_cfg[name]
            tiers.update(cfg.get("tiers", []))
            purposes.update(cfg.get("purposes", []))
            ou_any = ou_any or cfg.get("org_unit_scope") == "any"
            pt_any = pt_any or cfg.get("patient_scope") == "any"
        return Effective(
            roles=matched,
            tiers=tiers,
            org_unit_scope=None if ou_any else identity.org_units,
            patient_scope=None if pt_any else identity.patients,
            purposes=purposes,
        )

    async def decide(
        self,
        identity: Identity,
        tool: str,
        arguments: dict[str, Any],
        *,
        defaults: dict[str, Any] | None = None,
        tainted_by: set[str] | frozenset[str] = frozenset(),
        purpose: str | None = None,
        break_glass: str | None = None,
        extra_reasons: list[str] | None = None,
    ) -> Decision:
        tier = self.policy.tier_of(tool)
        args = copy.deepcopy(arguments or {})
        try:
            return await self._decide(
                identity, tool, tier, args, defaults or {}, tainted_by,
                purpose, break_glass, list(extra_reasons or []),
            )
        except _Deny as d:
            return Decision(DENY, d.rule, d.reason, tier, args,
                            patients=self._named_patients(tool, args))
        except Exception as exc:  # noqa: BLE001 -- fail closed on any fault (SR-14)
            return Decision(
                DENY, "pdp-error", f"Policy evaluation failed: {exc}", tier, args,
                patients=self._named_patients(tool, args),
            )

    async def _decide(
        self,
        identity: Identity,
        tool: str,
        tier: str | None,
        args: dict[str, Any],
        defaults: dict[str, Any],
        tainted_by: set[str] | frozenset[str],
        purpose: str | None = None,
        break_glass: str | None = None,
        extra_reasons: list[str] | None = None,
    ) -> Decision:
        if tier is None:
            raise _Deny(
                "default-deny-unclassified",
                f"Tool '{tool}' has no tier in the policy; unclassified tools are denied.",
            )
        if tool in self.policy.raw.get("disabled_tools", []):
            raise _Deny("tool-disabled", f"Tool '{tool}' is disabled by policy.")
        if self.read_only and tier == "T3":
            raise _Deny("read-only-mode", "The server is in read-only mode; writes are disabled.")

        eff = self.effective(identity)
        granting = eff.role_granting(tier, self.policy)
        if granting is None:
            raise _Deny(
                "role-tier",
                f"None of the user's roles {sorted(identity.roles) or '[]'} grants "
                f"tier {tier} (required by '{tool}').",
            )

        bindings: dict[str, Any] = {}
        self._apply_volume_cap(tier, args, bindings)
        await self._bind_org_units(tool, args, eff, bindings)
        await self._bind_patients(tool, args, eff, bindings)
        patients = await self._patient_targets(tool, tier, args)
        consent, override = await self._check_consent(
            tier, args, eff, purpose, break_glass, bindings, patients
        )

        reasons = (extra_reasons or []) + self._approval_reasons(
            tier, args, defaults, tainted_by
        )
        if override:
            reasons.insert(0, override)
        if reasons:
            return Decision(
                APPROVAL, "approval-required", "; ".join(reasons), tier, args,
                bindings, reasons, eff, consent, patients,
            )
        return Decision(
            PERMIT, f"permit:{granting}:{tier}",
            f"Role '{granting}' grants {tier}.", tier, args, bindings, [], eff,
            consent, patients,
        )

    # ------------------------------------------------------------------ #
    # Volume
    # ------------------------------------------------------------------ #
    def _limit_arg(self) -> str:
        return self.policy.section("volume").get("limit_argument", "limit")

    def _apply_volume_cap(self, tier: str, args: dict[str, Any], bindings: dict) -> None:
        cap = self.policy.section("volume").get("max_records", {}).get(tier)
        name = self._limit_arg()
        requested = args.get(name)
        if cap is not None and requested is not None and int(requested) > int(cap):
            bindings[name] = {"requested": requested, "bound": cap}
            args[name] = int(cap)

    def _approval_reasons(
        self,
        tier: str,
        args: dict[str, Any],
        defaults: dict[str, Any],
        tainted_by: set[str] | frozenset[str],
    ) -> list[str]:
        reasons = []
        approval = self.policy.section("approval")
        if tier in approval.get("required_tiers", []):
            reasons.append(f"tier {tier} operations require human approval")
        threshold = self.policy.section("volume").get("bulk_approval_threshold", {}).get(tier)
        name = self._limit_arg()
        requested = args.get(name, defaults.get(name))
        if threshold is not None and requested is not None and int(requested) > int(threshold):
            reasons.append(
                f"bulk request ({requested} records > threshold {threshold})"
            )
        for rule in self.policy.section("injection").get("taint_rules", []):
            sources = set(rule.get("source_tiers", [])) & set(tainted_by)
            if sources and tier in rule.get("gated_tiers", []):
                reasons.append(
                    "this session has consumed backend content from tier "
                    f"{', '.join(sorted(sources))}; escalation to {tier} needs a "
                    "fresh human instruction"
                )
                break
        return reasons

    # ------------------------------------------------------------------ #
    # Org-unit scope (DHIS2)
    # ------------------------------------------------------------------ #
    async def _ou_in_scope(self, uid: str, allowed: frozenset[str]) -> bool:
        if uid in allowed:
            return True
        if self._org_unit_path is None:
            return False
        if uid not in self._path_cache:
            self._path_cache[uid] = await self._org_unit_path(uid)
        path = self._path_cache[uid] or ""
        return any(part in allowed for part in path.split("/") if part)

    async def _bind_ou_value(self, value: str, allowed: frozenset[str]) -> str:
        out: list[str] = []
        explicit = False
        keywords = False
        for item in [i.strip() for i in str(value).split(";") if i.strip()]:
            if item == "USER_ORGUNIT":
                out.extend(sorted(allowed))
                explicit = explicit or bool(allowed)
            elif item.startswith("USER_ORGUNIT"):
                raise _Deny(
                    "org-unit-keyword-unbound",
                    f"'{item}' resolves against the backend service account, not "
                    "the acting user; name the org units explicitly.",
                )
            elif item.startswith(("LEVEL-", "OU_GROUP-")):
                keywords = True
                out.append(item)
            elif await self._ou_in_scope(item, allowed):
                explicit = True
                out.append(item)
            else:
                raise _Deny(
                    "org-unit-scope",
                    f"Org unit '{item}' is outside the user's assigned org units.",
                )
        if keywords and not explicit:
            raise _Deny(
                "org-unit-keyword-unbound",
                "LEVEL-/OU_GROUP- selections must be bounded by at least one "
                "explicit org unit within the user's scope.",
            )
        if not explicit:
            raise _Deny("no-org-unit-scope", "The user has no assigned org units.")
        return ";".join(dict.fromkeys(out))

    async def _bind_org_units(
        self, tool: str, args: dict[str, Any], eff: Effective, bindings: dict
    ) -> None:
        allowed = eff.org_unit_scope
        if allowed is None:
            return
        scope = self.policy.section("scope_bindings")
        for name in scope.get("org_unit_args", {}).get(tool, []):
            if args.get(name) in (None, ""):
                continue
            bound = await self._bind_ou_value(args[name], allowed)
            if bound != args[name]:
                bindings[name] = {"requested": args[name], "bound": bound}
                args[name] = bound

        dim_args = scope.get("org_unit_dimension_args", {}).get(tool, [])
        if not dim_args:
            return
        saw_ou = False
        for name in dim_args:
            items = list(args.get(name) or [])
            for i, item in enumerate(items):
                # Normalised: a padded or recased "ou" must not dodge binding
                # if the backend trims or ignores case.
                text = str(item).strip()
                if text.lower().startswith("ou:"):
                    saw_ou = True
                    bound = "ou:" + await self._bind_ou_value(text[3:], allowed)
                    if bound != item:
                        bindings[f"{name}[{i}]"] = {"requested": item, "bound": bound}
                        items[i] = bound
            if name in args:
                args[name] = items
        if not saw_ou:
            raise _Deny(
                "org-unit-dimension-required",
                "Analytics without an 'ou:' dimension or filter aggregates over "
                "the service account's whole hierarchy; add an org unit.",
            )

    # ------------------------------------------------------------------ #
    # Patient scope (FHIR)
    # ------------------------------------------------------------------ #
    async def _bind_patients(
        self, tool: str, args: dict[str, Any], eff: Effective, bindings: dict
    ) -> None:
        allowed = eff.patient_scope
        if allowed is None:
            return
        scope = self.policy.section("scope_bindings")

        for name in scope.get("patient_id_args", {}).get(tool, []):
            if str(args.get(name)) not in allowed:
                raise _Deny(
                    "patient-scope",
                    f"Patient '{args.get(name)}' is not among the user's patients.",
                )

        if tool in scope.get("fhir_search_tools", []):
            self._bind_search(args, allowed, bindings)
        if tool in scope.get("fhir_resource_tools", []):
            await self._check_resource_tool(tool, args, allowed)

    def _bind_search(self, args: dict[str, Any], allowed: frozenset[str], bindings: dict) -> None:
        rtype = args.get("resource_type")
        params = dict(args.get("params") or {})
        bad = unverifiable_patient_params(params)
        if bad:
            raise _Deny(
                "patient-scope-unverifiable",
                f"Search parameters {bad} name a patient indirectly and cannot be "
                "checked against the user's scope.",
            )
        if rtype == "Patient":
            key, ids = "_id", (split_ids(params["_id"]) if "_id" in params else None)
        elif rtype in PATIENT_COMPARTMENT_TYPES:
            key, ids = "patient", patient_param_values(params)
        else:
            return  # not patient data; the response gate still re-checks
        if ids is None:
            if not allowed:
                raise _Deny("no-patient-scope", "The user has no assigned patients.")
            params[key] = ",".join(sorted(allowed))
            bindings[f"params.{key}"] = {"requested": None, "bound": params[key]}
        elif not ids or not set(ids) <= allowed:
            raise _Deny(
                "patient-scope",
                f"Search names patients outside the user's scope: "
                f"{sorted(set(ids) - allowed)}.",
            )
        args["params"] = params

    async def _check_resource_tool(
        self, tool: str, args: dict[str, Any], allowed: frozenset[str]
    ) -> None:
        rtype = args.get("resource_type")
        rid = args.get("resource_id")
        if tool == "fhir_read":
            if rtype == "Patient" and rid not in allowed:
                raise _Deny("patient-scope", f"Patient '{rid}' is not among the user's patients.")
            return  # non-Patient reads are re-checked by the response gate

        body = args.get("resource") if isinstance(args.get("resource"), dict) else None
        if tool == "fhir_create":
            if rtype == "Patient" or (body or {}).get("resourceType") == "Patient":
                raise _Deny(
                    "patient-create-requires-any-scope",
                    "Creating a Patient requires unrestricted patient scope.",
                )
        elif rtype == "Patient":
            if rid not in allowed:
                raise _Deny("patient-scope", f"Patient '{rid}' is not among the user's patients.")
        else:
            if self._fetch_fhir is None:
                raise _Deny(
                    "patient-scope-unverifiable",
                    "Cannot verify which patient the target resource belongs to.",
                )
            existing = await self._fetch_fhir(rtype, rid)
            if existing is None and tool != "fhir_update":
                raise _Deny(
                    "patient-scope-unverifiable",
                    f"{rtype}/{rid} was not found, so its patient cannot be verified.",
                )
            if existing is not None and not resource_in_scope(existing, allowed):
                raise _Deny(
                    "patient-scope",
                    f"{rtype}/{rid} belongs to a patient outside the user's scope.",
                )

        if body is not None:
            ids = patient_ids_in(body)
            if ids is not None and (not ids or not ids <= allowed):
                raise _Deny(
                    "patient-scope",
                    "The submitted resource references patients outside the user's scope.",
                )
        if tool == "fhir_patch":
            for op in args.get("patch_document") or []:
                path = str((op or {}).get("path", ""))
                if path.startswith(_PATIENT_FIELDS_IN_PATCH):
                    raise _Deny(
                        "patch-reassigns-patient",
                        f"JSON Patch path '{path}' would change patient ownership.",
                    )
                if patient_refs_in((op or {}).get("value")) - allowed:
                    raise _Deny(
                        "patch-references-patient",
                        f"JSON Patch at '{path}' references a patient outside "
                        "the user's scope.",
                    )

    # ------------------------------------------------------------------ #
    # Consent (FHIR Consent; FR-09, PR-03)
    # ------------------------------------------------------------------ #
    def _named_patients(self, tool: str, args: dict[str, Any]) -> set[str]:
        """Patients the request names in its arguments (no backend lookup)."""
        try:
            return self._named(tool, args)
        except Exception:  # noqa: BLE001 -- only feeds the audit record
            return set()

    async def _patient_targets(
        self, tool: str, tier: str, args: dict[str, Any]
    ) -> set[str]:
        """Patients the (bound) request names. Anything it reaches without
        naming -- an unscoped search, a non-Patient read by id -- is checked
        on the response side instead."""
        out = self._named(tool, args)
        rtype, rid = args.get("resource_type"), args.get("resource_id")
        if (tool in self.policy.section("scope_bindings").get("fhir_resource_tools", [])
                and rtype != "Patient" and rid and tool != "fhir_read"
                and self._fetch_fhir is not None and self.consent_gated(tier)):
            # A write to an existing clinical resource touches its owner.
            existing = await self._fetch_fhir(rtype, rid)
            if existing is not None:
                out.update(patient_ids_in(existing) or set())
        return out

    def _named(self, tool: str, args: dict[str, Any]) -> set[str]:
        scope = self.policy.section("scope_bindings")
        out: set[str] = set()
        for name in scope.get("patient_id_args", {}).get(tool, []):
            if args.get(name) not in (None, ""):
                out.add(str(args[name]))
        rtype = args.get("resource_type")
        if tool in scope.get("fhir_search_tools", []):
            params = args.get("params") or {}
            if rtype == "Patient" and "_id" in params:
                out.update(split_ids(params["_id"]))
            elif rtype in PATIENT_COMPARTMENT_TYPES:
                out.update(patient_param_values(params) or [])
        if tool in scope.get("fhir_resource_tools", []):
            rid = args.get("resource_id")
            if rtype == "Patient" and rid:
                out.add(str(rid))
            body = args.get("resource") if isinstance(args.get("resource"), dict) else None
            if body is not None:
                out.update(patient_ids_in(body) or set())
        return out

    def consent_gated(self, tier: str | None) -> bool:
        cfg = self.policy.section("consent")
        return bool(cfg.get("enabled")) and tier in cfg.get("gated_tiers", [])

    async def consent_refusals(
        self, patients: set[str], tier: str | None, purpose: str | None
    ) -> dict[str, list[str]]:
        """Patients whose consent refuses this access -> refusing Consent ids.

        Raises on any failure to obtain consents: the caller denies (SR-14).
        """
        if not patients:
            return {}
        if self._fetch_consents is None:
            raise RuntimeError("no consent source is configured")
        cfg = self.policy.section("consent")
        ctx = ConsentContext(
            purpose_code=(cfg.get("purpose_codes") or {}).get(purpose or ""),
            action_code=(cfg.get("tier_actions") or {}).get(tier or ""),
        )
        by_patient: dict[str, list[dict[str, Any]]] = {}
        for consent in await self._fetch_consents(sorted(patients)):
            pid = consent_subject(consent)
            if pid in patients:
                by_patient.setdefault(pid, []).append(consent)
        mode = cfg.get("mode", "opt-out")
        out = {}
        for pid in patients:
            verdict = evaluate(by_patient.get(pid, []), ctx, mode)
            if verdict.effect == CONSENT_DENY:
                out[pid] = verdict.consent_ids
        return out

    async def _check_consent(
        self,
        tier: str,
        args: dict[str, Any],
        eff: Effective,
        purpose: str | None,
        break_glass: str | None,
        bindings: dict,
        patients: set[str],
    ) -> tuple[dict[str, Any] | None, str | None]:
        """Return (audit summary, break-glass approval reason or None)."""
        if not self.consent_gated(tier):
            return None, None
        cfg = self.policy.section("consent")
        summary: dict[str, Any] = {
            "mode": cfg.get("mode", "opt-out"),
            "purpose_code": (cfg.get("purpose_codes") or {}).get(purpose or ""),
            "action_code": (cfg.get("tier_actions") or {}).get(tier),
            "patients_checked": len(patients),
            "refused": 0,
            "excluded_from_search": 0,
            "override": None,
        }
        if not patients:
            summary["checked_at"] = "response"
            return summary, None
        try:
            refused = await self.consent_refusals(patients, tier, purpose)
        except Exception as exc:  # unverifiable consent denies (SR-14)
            raise _Deny("consent-unverifiable",
                        f"Consent could not be verified, so access is refused: {exc}") from exc
        summary["refused"] = len(refused)
        if not refused:
            return summary, None

        # A search the PDP bound to the user's patients on their behalf drops
        # the refusing patients instead of failing the whole query.
        for key in ("patient", "_id"):
            bound = bindings.get(f"params.{key}")
            if bound and bound.get("requested") is None:
                keep = sorted(set(split_ids(bound["bound"])) - set(refused))
                if not keep:
                    raise _Deny("consent-denied",
                                "Every patient in scope has refused this access.")
                args["params"][key] = ",".join(keep)
                bound["bound"] = args["params"][key]
                summary["excluded_from_search"] = len(refused)
                return summary, None

        roles = set((cfg.get("break_glass") or {}).get("roles", []))
        if break_glass and roles & set(eff.roles):
            summary["override"] = "break-glass-requested"
            return summary, (
                "consent override (break-glass): the patient's consent refuses "
                f"this access; recorded justification: {break_glass}"
            )
        names = ", ".join(sorted(refused))
        raise _Deny(
            "consent-denied",
            f"The consent of patient(s) {names} refuses this access for purpose "
            f"'{purpose}'. A clinician may declare a break-glass justification, "
            "which still needs human approval.",
        )
