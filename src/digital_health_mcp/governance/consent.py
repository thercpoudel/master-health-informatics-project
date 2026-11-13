"""Consent evaluation (FR-09, PR-03) over HL7 FHIR ``Consent`` resources.

The policy decision point asks, for every patient a consent-gated
invocation touches, whether that patient's recorded consent permits the
access for the declared purpose. The answer comes from the FHIR server
itself (``Consent?patient=...&status=active``) on every invocation -- there
is no cross-call cache, so a withdrawal takes effect on the next call.

Evaluation follows the FHIR R5 model, with R4 shapes accepted:

* R5 -- ``Consent.decision`` (deny | permit) is the base; each
  ``provision`` that applies is an exception that flips it, and nested
  provisions are exceptions to their parent.
* R4 -- ``Consent.provision.type`` (deny | permit) states the effect of
  each provision directly; the base is permit.

A provision applies when its ``period`` covers now and its ``purpose`` /
``action`` lists (if present) include the purpose-of-use and action of the
request. A provision restricted to particular ``actor`` values cannot be
matched to the acting user reliably, so it is applied only when it would
*deny* (fail safe) and ignored when it would grant. Several consents combine
deny-overrides. Under ``opt-in`` the absence of an applicable permit is a
denial; under ``opt-out`` (the default) only an explicit refusal denies.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from .fhir_scope import parse_patient_reference

PERMIT = "permit"
DENY = "deny"
NONE = "none"  # no consent says anything about this access

PURPOSE_SYSTEM = "http://terminology.hl7.org/CodeSystem/v3-ActReason"
ACTION_SYSTEM = "http://terminology.hl7.org/CodeSystem/consentaction"


@dataclass(frozen=True)
class ConsentContext:
    purpose_code: str | None  # v3-ActReason, e.g. TREAT, COC, PUBHLTH, ETREAT
    action_code: str | None  # consentaction, e.g. access, correct
    now: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class ConsentDecision:
    effect: str  # permit | deny | none
    consent_ids: list[str] = field(default_factory=list)
    reason: str = ""


def consent_subject(consent: dict[str, Any]) -> str | None:
    """The Patient a Consent is about (R5 ``subject``, R4 ``patient``)."""
    for key in ("subject", "patient"):
        ref = consent.get(key)
        if isinstance(ref, dict):
            pid = parse_patient_reference(ref.get("reference", ""))
            if pid:
                return pid
    return None


def _parse_dt(value: Any, end_of_day: bool = False) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    text = value.replace("Z", "+00:00")
    if len(text) == 10:  # a bare date covers the whole day
        text += "T23:59:59+00:00" if end_of_day else "T00:00:00+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _period_covers(period: Any, now: datetime) -> bool:
    if not isinstance(period, dict):
        return True
    start = _parse_dt(period.get("start"))
    end = _parse_dt(period.get("end"), end_of_day=True)
    return (start is None or start <= now) and (end is None or now <= end)


def _codes(concepts: Iterable[Any]) -> set[str]:
    """Codes from a list of Coding or CodeableConcept."""
    out: set[str] = set()
    for c in concepts or []:
        if not isinstance(c, dict):
            continue
        if c.get("code"):
            out.add(str(c["code"]))
        for coding in c.get("coding") or []:
            if isinstance(coding, dict) and coding.get("code"):
                out.add(str(coding["code"]))
    return out


def _applies(prov: dict[str, Any], ctx: ConsentContext) -> bool:
    if not _period_covers(prov.get("period"), ctx.now):
        return False
    purposes = _codes(prov.get("purpose") or [])
    if purposes and (ctx.purpose_code is None or ctx.purpose_code not in purposes):
        return False
    actions = _codes(prov.get("action") or [])
    return not (actions and (ctx.action_code is None or ctx.action_code not in actions))


def _as_list(value: Any) -> list[dict[str, Any]]:
    if isinstance(value, dict):
        return [value]
    return [v for v in value or [] if isinstance(v, dict)]


def _walk(provisions: list[dict[str, Any]], effect: str, ctx: ConsentContext,
          r4: bool) -> str:
    for prov in provisions:
        if not _applies(prov, ctx):
            continue
        if r4:
            new = prov.get("type") if prov.get("type") in (DENY, PERMIT) else effect
        else:
            new = DENY if effect == PERMIT else PERMIT
        if prov.get("actor") and new == PERMIT:
            continue  # cannot verify the actor: never let it grant
        effect = _walk(_as_list(prov.get("provision")), new, ctx, r4)
    return effect


def evaluate_one(consent: dict[str, Any], ctx: ConsentContext) -> str:
    """Effect of one Consent for this request: permit, deny or none."""
    if consent.get("status") != "active":
        return NONE
    if not _period_covers(consent.get("period"), ctx.now):
        return NONE
    provisions = _as_list(consent.get("provision"))
    decision = consent.get("decision")
    if decision in (DENY, PERMIT):
        return _walk(provisions, decision, ctx, r4=False)
    if any("type" in p for p in provisions):  # R4 shape
        return _walk(provisions, PERMIT, ctx, r4=True)
    return NONE  # neither shape: says nothing we can act on


def evaluate(consents: list[dict[str, Any]], ctx: ConsentContext,
             mode: str = "opt-out") -> ConsentDecision:
    """Combine a patient's consents (deny-overrides) under ``mode``."""
    effects = [(str(c.get("id") or "?"), evaluate_one(c, ctx)) for c in consents]
    denied = [cid for cid, e in effects if e == DENY]
    if denied:
        return ConsentDecision(DENY, denied, "the patient's consent refuses this access")
    permitted = [cid for cid, e in effects if e == PERMIT]
    if permitted:
        return ConsentDecision(PERMIT, permitted, "permitted by the patient's consent")
    if mode == "opt-in":
        return ConsentDecision(DENY, [], "no consent on record permits this access (opt-in)")
    return ConsentDecision(NONE, [], "no applicable consent on record (opt-out)")
