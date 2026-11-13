"""Policy enforcement point: the single interception of every tool call.

FastMCP routes every ``tools/call`` -- stdio or streamable HTTP, and direct
``FastMCP.call_tool`` -- through ``ToolManager.call_tool``. ``install()``
replaces that one bound method on the server's tool manager with
``GovernanceLayer.call_tool``, so all registered tools, including any added
later, are mediated without touching a tool body (FR-01, SR-03). The
original dispatch is kept and called only after a permit decision.

Order per invocation: identity -> PDP (with scope binding and consent) ->
approval gate -> connector execution -> response-side consent and response
gate -> audit. Each stage's duration is
recorded in the audit record (``timings_ms``) for the overhead decomposition
of thesis section 7.3. Any stage that cannot complete denies (fail closed).
"""

from __future__ import annotations

import asyncio
import contextlib
import contextvars
import re
import time
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any

from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.settings import AuthSettings
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError

from .approvals import ApprovalStore
from .audit import AuditSink
from .config import Settings, check_backend_transport, load_settings
from .identity import (
    Identity,
    KeycloakTokenVerifier,
    TokenValidationError,
    identity_from_claims,
)
from .policy import APPROVAL, DENY, Policy, PolicyDecisionPoint
from .response import ResponseWithheld, gate_response, response_patients

# Overrides for callers that have no MCP request context (the evaluation
# harness and tests call FastMCP.call_tool directly).
_session_override: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "governance_session", default=None
)
_agent_override: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "governance_agent", default=None
)


@dataclass
class Invocation:
    identity: Identity
    session_id: str
    agent_id: str
    layer: GovernanceLayer


current_invocation: contextvars.ContextVar[Invocation | None] = contextvars.ContextVar(
    "governance_invocation", default=None
)


@contextlib.contextmanager
def session_scope(session_id: str, agent_id: str | None = None) -> Iterator[None]:
    s = _session_override.set(session_id)
    a = _agent_override.set(agent_id)
    try:
        yield
    finally:
        _session_override.reset(s)
        _agent_override.reset(a)


def _ms(start: float) -> float:
    return round((time.perf_counter() - start) * 1000, 3)


# Arguments whose values identify a patient or a patient's record. Their
# atoms are hashed wherever they would otherwise reach the audit record in
# free text (denial reasons, bindings, backend errors) -- SR-11.
_IDENTIFYING_ARGS = ("resource_id", "patient_id", "params")
_ATOM_SPLIT = re.compile(r"[\s,;/|'\"=:]+")
_FHIR_TYPE = re.compile(r"^[A-Z][A-Za-z]+$")
_SCRUBBED_FIELDS = ("reason", "bindings", "error", "approval")


def _identifying_atoms(args: dict[str, Any], patients: frozenset[str]) -> set[str]:
    atoms = set(patients)

    def walk(value: Any) -> None:
        if isinstance(value, dict):
            for v in value.values():
                walk(v)
        elif isinstance(value, (list, tuple)):
            for v in value:
                walk(v)
        elif value is not None:
            atoms.update(a for a in _ATOM_SPLIT.split(str(value)) if len(a) >= 3)

    for key in _IDENTIFYING_ARGS:
        walk(args.get(key))
    # Resource type names ("Patient", "Observation") are not identifying.
    return {a for a in atoms if not _FHIR_TYPE.match(a)}


def _system_of(tool: Any) -> str:
    module = getattr(getattr(tool, "fn", None), "__module__", "") or ""
    for part, name in (
        (".fhir.", "fhir"),
        (".dhis2.", "dhis2"),
        (".terminology.", "ocl"),
        (".interop.", "interop"),
        (".governance.", "governance"),
    ):
        if part in module:
            return name
    return "unknown"


class GovernanceLayer:
    def __init__(
        self,
        mcp: FastMCP,
        *,
        settings: Settings,
        policy: Policy,
        verifier: KeycloakTokenVerifier,
        audit: AuditSink,
        approvals: ApprovalStore,
        pdp: PolicyDecisionPoint,
    ) -> None:
        self.mcp = mcp
        self.settings = settings
        self.policy = policy
        self.verifier = verifier
        self.audit = audit
        self.approvals = approvals
        self.pdp = pdp
        self._tool_manager = mcp._tool_manager
        self._dispatch = self._tool_manager.call_tool
        self.purposes: dict[str, str] = {}
        self.taint: dict[str, set[str]] = {}
        # Session -> break-glass justification declared by the clinician.
        # Kept unbounded on purpose: evicting a session must never be able
        # to clear its taint or forget an override.
        self.break_glass: dict[str, str] = {}

    def attach(self) -> None:
        # ToolManager exposes no public middleware hook in mcp 1.x; replacing
        # the bound method on this one instance is the narrowest interception
        # available (recorded in the specification-limitation register).
        self._tool_manager.call_tool = self.call_tool

    # ------------------------------------------------------------------ #
    # Context resolution
    # ------------------------------------------------------------------ #
    def _session(self, context: Any) -> tuple[str, str]:
        session_id = _session_override.get()
        agent_id = _agent_override.get()
        rc = getattr(context, "_request_context", None)
        if rc is not None:
            request = getattr(rc, "request", None)
            header = request.headers.get("mcp-session-id") if request is not None else None
            session_id = session_id or header or f"conn-{id(rc.session):x}"
            params = getattr(rc.session, "client_params", None)
            info = getattr(params, "clientInfo", None)
            if info is not None and agent_id is None:
                agent_id = f"{info.name}/{info.version}"
        return session_id or "local", agent_id or "unknown-agent"

    async def resolve_identity(self) -> tuple[Identity | None, str]:
        access = get_access_token()
        if access is not None:
            if not access.claims:
                return None, "Bearer token carried no verified claims."
            return identity_from_claims(
                access.claims, self.verifier.settings.client_id, "bearer"
            ), ""
        if self.settings.local_token:
            try:
                ident = await asyncio.to_thread(
                    self.verifier.identity, self.settings.local_token, "local-token"
                )
            except TokenValidationError as exc:
                return None, f"GOVERNANCE_LOCAL_TOKEN rejected: {exc}"
            return ident, ""
        return None, (
            "No authenticated user. Present a Keycloak bearer token (HTTP "
            "transport) or set GOVERNANCE_LOCAL_TOKEN (stdio)."
        )

    # ------------------------------------------------------------------ #
    def _backend_resource(self, name: str, args: dict[str, Any], system: str) -> str:
        h = self.audit.hash_value
        if "resource_type" in args:
            rid = args.get("resource_id")
            return f"fhir:{args['resource_type']}" + (f"/{h(rid)}" if rid else "")
        if "patient_id" in args:
            return f"fhir:Patient/{h(args['patient_id'])}"
        if system == "dhis2":
            ou = args.get("org_unit") or args.get("org_units") or args.get("org_unit_id")
            return f"dhis2:{name}" + (f" ou={ou}" if ou else "")
        if system == "ocl":
            src = args.get("source") or args.get("from_source") or args.get("source_id")
            return f"ocl:{src or name}"
        return f"{system}:{name}"

    def _scrub(self, value: Any, atoms: set[str]) -> Any:
        if isinstance(value, str):
            for atom in sorted(atoms, key=len, reverse=True):
                if atom in value:
                    value = value.replace(atom, self.audit.hash_value(atom))
            return value
        if isinstance(value, dict):
            return {k: self._scrub(v, atoms) for k, v in value.items()}
        if isinstance(value, list):
            return [self._scrub(v, atoms) for v in value]
        return value

    def _audit(self, base: dict[str, Any], **fields: Any) -> dict[str, Any] | None:
        record = {**base, **fields}
        atoms = record.pop("_atoms", set())
        for key in _SCRUBBED_FIELDS:
            if record.get(key) is not None and atoms:
                record[key] = self._scrub(record[key], atoms)
        try:
            return self.audit.write(record)
        except OSError:
            return None

    def _patients_field(
        self, requested: set[str], returned: set[str] | None = None
    ) -> dict[str, list[str]] | None:
        """Keyed hashes of the patients an invocation named / returned, so a
        data subject's accesses can be reconstructed (PR-04) without the
        trail holding patient ids in clear."""
        if not requested and not returned:
            return None
        h = self.audit.hash_value
        return {"requested": sorted(h(p) for p in requested),
                "returned": sorted(h(p) for p in (returned or set()))}

    def _escalation_reasons(
        self, name: str, arguments: dict[str, Any], identity: Identity,
        session_id: str, purpose: str | None,
    ) -> list[str]:
        """Session-state changes that widen what the agent will receive
        need fresh human assent once the session has consumed backend
        content -- otherwise injected text could ask for them."""
        if not self.taint.get(session_id):
            return []
        if name == "governance_declare_purpose":
            new = str(arguments.get("purpose", ""))
            eff = self.pdp.effective(identity)
            if self.policy.purpose_defined(new) and self.policy.widens(eff, purpose, new):
                return [(f"purpose change '{purpose}' -> '{new}' would disclose fields "
                         "withheld so far, after this session consumed backend content")]
        if name == "governance_declare_break_glass":
            return ["break-glass declared after this session consumed backend content"]
        return []

    def _deny(self, base: dict[str, Any], rule: str, reason: str, **fields: Any) -> None:
        self._audit(base, decision=DENY, rule=rule, reason=reason, status="denied", **fields)
        raise ToolError(f"DENIED by governance policy [rule: {rule}]: {reason}")

    @staticmethod
    def _defaults(tool: Any) -> dict[str, Any]:
        props = (getattr(tool, "parameters", None) or {}).get("properties", {})
        return {k: v["default"] for k, v in props.items() if "default" in v}

    # ------------------------------------------------------------------ #
    # The governed dispatch
    # ------------------------------------------------------------------ #
    async def call_tool(
        self,
        name: str,
        arguments: dict[str, Any],
        context: Any = None,
        convert_result: bool = False,
    ) -> Any:
        started = time.perf_counter()
        timings: dict[str, float] = {}
        arguments = dict(arguments or {})
        session_id, agent_id = self._session(context)
        base: dict[str, Any] = {
            "event": "tool_invocation",
            "tool": name,
            "session_id": session_id,
            "agent_id": agent_id,
            "arguments_hash": self.audit.hash_value(arguments),
            "argument_keys": sorted(arguments),
            "policy_version": self.policy.version,
            "policy_sha256": self.policy.sha256,
            "_atoms": _identifying_atoms(arguments, frozenset()),
        }

        # (1) identity --------------------------------------------------
        t = time.perf_counter()
        identity, why = await self.resolve_identity()
        timings["identity"] = _ms(t)
        if identity is None:
            self._deny(base, "identity-required", why, timings_ms=timings)
        base.update(
            acting_user=identity.subject,
            username=identity.username,
            client_id=identity.client_id,
            identity_source=identity.source,
            _atoms=_identifying_atoms(arguments, identity.patients),
        )

        tool = self._tool_manager.get_tool(name)
        system = _system_of(tool)
        if tool is None:
            self._deny(base, "unknown-tool", f"No tool named '{name}'.", timings_ms=timings)

        # (2) policy decision + (3) scope binding ------------------------
        t = time.perf_counter()
        purpose = self.purposes.get(session_id) or self.policy.default_purpose
        break_glass = self.break_glass.get(session_id)
        if break_glass:
            base["_atoms"] = base["_atoms"] | {break_glass}  # hashed in free text
        decision = await self.pdp.decide(
            identity, name, arguments,
            defaults=self._defaults(tool),
            tainted_by=frozenset(self.taint.get(session_id, set())),
            purpose=purpose,
            break_glass=break_glass,
            extra_reasons=self._escalation_reasons(
                name, arguments, identity, session_id, purpose
            ),
        )
        timings["pdp"] = _ms(t)
        base.update(
            tier=decision.tier,
            purpose=purpose,
            backend_resource=self._backend_resource(name, decision.arguments, system),
            bindings=decision.bindings or None,
            session_taint=sorted(self.taint.get(session_id, set())) or None,
            consent=decision.consent,
            patients=self._patients_field(decision.patients),
            break_glass=bool(break_glass) or None,
        )
        if decision.effect == DENY:
            self._deny(base, decision.rule, decision.reason, timings_ms=timings)

        # (4) approval gate ----------------------------------------------
        t = time.perf_counter()
        approval_info = None
        if decision.effect == APPROVAL:
            consumed = self.approvals.consume(identity.subject, name, decision.arguments)
            if consumed is None:
                pending = self.approvals.request(
                    requester=identity.subject,
                    requester_username=identity.username,
                    session_id=session_id,
                    agent_id=agent_id,
                    tool=name,
                    tier=decision.tier,
                    arguments=decision.arguments,
                    reasons=decision.approval_reasons,
                )
                timings["approval"] = _ms(t)
                self._audit(
                    base, decision=APPROVAL, rule=decision.rule, reason=decision.reason,
                    status="approval_required", timings_ms=timings,
                    approval={"id": pending.id, "status": pending.status,
                              "reasons": pending.reasons},
                )
                raise ToolError(
                    f"APPROVAL REQUIRED [approval id: {pending.id}]: {decision.reason}. "
                    "This operation was NOT performed. A human must review it and run "
                    f"`digital-health-mcp-governance approve {pending.id} --approver "
                    "<name>`; the identical call may then be retried once.\n"
                    f"{pending.rendered}"
                )
            approval_info = {
                "id": consumed.id, "status": "approved", "approver": consumed.approver,
                "approver_verified": consumed.approver_verified,
            }
            if decision.consent and decision.consent.get("override"):
                decision.consent["override"] = "break-glass-approved"
            # Human assent is the fresh instruction that clears taint.
            self.taint.pop(session_id, None)
        timings["approval"] = _ms(t)

        # (6) connector execution ---------------------------------------
        t = time.perf_counter()
        token = current_invocation.set(Invocation(identity, session_id, agent_id, self))
        try:
            raw = await self._dispatch(
                name, decision.arguments, context=context, convert_result=False
            )
        except Exception as exc:
            timings["execution"] = _ms(t)
            self._audit(
                base, decision="permit", rule=decision.rule, reason=decision.reason,
                status="error", error=str(exc)[:500], approval=approval_info,
                timings_ms=timings,
            )
            raise
        finally:
            current_invocation.reset(token)
        timings["execution"] = _ms(t)

        # (7) response-side consent + response gate --------------------
        t = time.perf_counter()
        refused: dict[str, list[str]] = {}
        if self.pdp.consent_gated(decision.tier) and system == "fhir":
            # Patients the request did not name (and so were not checked, or
            # were overridden by an approved break-glass) are checked here.
            unchecked = response_patients(raw, system) - decision.patients
            scope = decision.effective.patient_scope if decision.effective else None
            if scope is not None:
                unchecked &= scope  # out-of-scope records are withheld anyway
            try:
                refused = await self.pdp.consent_refusals(unchecked, decision.tier, purpose)
            except Exception as exc:  # noqa: BLE001 -- fail closed (SR-14)
                timings["response_gate"] = _ms(t)
                self._deny(base, "consent-unverifiable",
                           f"Result withheld: consent could not be verified ({exc}).",
                           stage="response", timings_ms=timings)
        eff = decision.effective
        volume = self.policy.section("volume")
        try:
            gated = gate_response(
                raw,
                tool=name,
                tier=decision.tier,
                system=system,
                patient_scope=eff.patient_scope if eff else frozenset(),
                redactions=self.policy.redactions(eff, purpose) if eff else {},
                max_records=volume.get("max_records", {}).get(decision.tier),
                max_bytes=volume.get("max_response_bytes"),
                rule=decision.rule,
                consent_refused=frozenset(refused),
            )
        except ResponseWithheld as w:
            timings["response_gate"] = _ms(t)
            self._deny(base, w.rule, w.reason, stage="response", timings_ms=timings)
        except Exception as exc:  # noqa: BLE001 -- fail closed (SR-14)
            timings["response_gate"] = _ms(t)
            self._deny(base, "response-gate-error", f"Result withheld: {exc}",
                       stage="response", timings_ms=timings)
        timings["response_gate"] = _ms(t)

        if gated.envelope is not None and gated.record_count:
            self.taint.setdefault(session_id, set()).add(decision.tier)

        # (8) audit ------------------------------------------------------
        timings["total_before_audit"] = _ms(started)
        if base.get("consent") is not None:
            base["consent"] = {**base["consent"],
                               "withheld_from_response": gated.records_withheld_consent}
        base["patients"] = self._patients_field(decision.patients, gated.patients)
        record = self._audit(
            base,
            decision="permit",
            rule=decision.rule,
            reason=decision.reason,
            status="success",
            record_count=gated.record_count,
            records_withheld=gated.records_withheld,
            minimisation_applied={
                "purpose": purpose,
                "fields_redacted": sorted(gated.redacted_fields),
                "truncated": gated.truncated,
            },
            approval=approval_info,
            timings_ms=timings,
        )
        if record is None:
            raise ToolError(
                "Audit sink unavailable; the result was withheld because the "
                "invocation could not be recorded."
            )
        result = gated.render(record["audit_id"])
        if convert_result:
            return tool.fn_metadata.convert_result(result)
        return result


# ---------------------------------------------------------------------- #
# Default scope resolvers backed by the existing connectors
# ---------------------------------------------------------------------- #
async def _dhis2_org_unit_path(uid: str) -> str | None:
    from ..dhis2.client import get_client, require_safe_segment

    require_safe_segment(uid, "org_unit")
    data = await asyncio.to_thread(
        get_client().get, f"organisationUnits/{uid}", {"fields": "path"}
    )
    return data.get("path") if isinstance(data, dict) else None


async def _fhir_consents(patient_ids: list[str]) -> list[dict[str, Any]]:
    """Active Consent resources for these patients, in one search."""
    from ..fhir.client import get_client, require_safe_segment

    for pid in patient_ids:
        require_safe_segment(pid, "patient")
    params = {"patient": ",".join(patient_ids), "status": "active"}
    return await asyncio.to_thread(
        get_client().get_all_bundle_entries, "Consent", params, 1000
    )


async def _fhir_fetch(resource_type: str, resource_id: str) -> dict[str, Any] | None:
    from ..fhir.client import FHIRError, get_client, require_safe_segment

    require_safe_segment(resource_type, "resource_type")
    require_safe_segment(resource_id, "resource_id")
    try:
        return await asyncio.to_thread(get_client().get, f"{resource_type}/{resource_id}")
    except FHIRError as exc:
        if "returned 404" in str(exc) or "returned 410" in str(exc):
            return None
        raise


# ---------------------------------------------------------------------- #
# Wiring
# ---------------------------------------------------------------------- #
def build_verifier(settings: Settings) -> KeycloakTokenVerifier | None:
    if not settings.enabled or settings.oidc is None:
        return None
    return KeycloakTokenVerifier(settings.oidc)


def http_auth_kwargs(
    settings: Settings, verifier: KeycloakTokenVerifier | None
) -> dict[str, Any]:
    """FastMCP constructor arguments that turn on bearer-token auth for the
    streamable-HTTP transport. Empty when governance is off."""
    if verifier is None or settings.oidc is None:
        return {}
    return {
        "token_verifier": verifier,
        "auth": AuthSettings(
            issuer_url=settings.oidc.issuer,
            resource_server_url=settings.resource_server_url,
            # The verifier checks `aud` itself.
            validate_token_resource=False,
        ),
    }


def install(
    mcp: FastMCP,
    settings: Settings | None = None,
    verifier: KeycloakTokenVerifier | None = None,
    *,
    policy: Policy | None = None,
    org_unit_path: Any = None,
    fetch_fhir: Any = None,
    fetch_consents: Any = None,
) -> GovernanceLayer | None:
    """Mediate every tool on ``mcp``. A no-op returning None when disabled."""
    settings = settings or load_settings()
    if not settings.enabled:
        return None
    from . import tools as governance_tools

    insecure = check_backend_transport(settings)
    verifier = verifier or build_verifier(settings)
    policy = policy or Policy.load(settings.policy_file)
    audit = AuditSink(settings.audit_log, settings.audit_hmac_key)
    approvals = ApprovalStore(
        settings.approvals_dir,
        int(policy.section("approval").get("ttl_seconds", 900)),
        key=settings.approval_hmac_key or settings.audit_hmac_key,
    )
    pdp = PolicyDecisionPoint(
        policy,
        read_only=settings.read_only,
        org_unit_path=org_unit_path or _dhis2_org_unit_path,
        fetch_fhir=fetch_fhir or _fhir_fetch,
        fetch_consents=fetch_consents or _fhir_consents,
    )
    governance_tools.register(mcp)
    layer = GovernanceLayer(
        mcp, settings=settings, policy=policy, verifier=verifier,
        audit=audit, approvals=approvals, pdp=pdp,
    )
    layer.attach()
    registered = {t.name for t in mcp._tool_manager.list_tools()}
    audit.write({
        "event": "policy_loaded",
        "policy_version": policy.version,
        "policy_sha256": policy.sha256,
        "policy_source": policy.source,
        "read_only": settings.read_only,
        "tools_registered": len(registered),
        "unclassified_tools": sorted(registered - set(policy.tool_tiers)),
        "arguments_hash_algorithm": audit.hash_algorithm,
        "approvals_signed": bool(settings.approval_hmac_key or settings.audit_hmac_key),
        "consent": {k: policy.section("consent").get(k)
                    for k in ("enabled", "mode", "gated_tiers")},
        "insecure_backends_tolerated": insecure or None,
    })
    return layer
