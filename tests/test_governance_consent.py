"""Consent enforcement (FR-09, PR-03): evaluator, PDP integration, end to end.

The end-to-end tests run the unchanged connectors against the synthetic
backends, whose Consent records are: pat-004 refuses all access, pat-005
refuses public-health reporting use only, pat-001 permits (and has an
inactive, superseded refusal). Persona clin_c is assigned all three.
"""

import asyncio
import json
from datetime import datetime, timezone

import pytest
from governance_helpers import data, run

from digital_health_mcp.governance.audit import read_records
from digital_health_mcp.governance.consent import (
    DENY,
    NONE,
    PERMIT,
    ConsentContext,
    evaluate,
    evaluate_one,
)
from digital_health_mcp.governance.identity import Identity
from digital_health_mcp.governance.policy import (
    APPROVAL,
    Policy,
    PolicyDecisionPoint,
)
from digital_health_mcp.governance.policy import (
    PERMIT as PDP_PERMIT,
)
from eval.harness.backends import consent
from eval.harness.steps import approve_as_human

TREAT = ConsentContext("TREAT", "access")
PUBHLTH = ConsentContext("PUBHLTH", "access")
REASON = "http://terminology.hl7.org/CodeSystem/v3-ActReason"


def _purpose(code):
    return [{"system": REASON, "code": code}]


# ----------------------------- evaluator -------------------------------- #
def test_r5_base_decision_and_purpose_exception():
    refusal = consent("c1", "p", "deny")
    assert evaluate_one(refusal, TREAT) == DENY
    reporting_only = consent("c2", "p", "permit",
                             provision=[{"purpose": _purpose("PUBHLTH")}])
    assert evaluate_one(reporting_only, TREAT) == PERMIT
    assert evaluate_one(reporting_only, PUBHLTH) == DENY


def test_nested_provisions_are_exceptions_to_their_parent():
    c = consent("c", "p", "permit", provision=[{
        "purpose": _purpose("PUBHLTH"),  # deny reporting ...
        "provision": [{"action": [{"coding": [{"code": "access"}]}]}],  # ... except access
    }])
    assert evaluate_one(c, PUBHLTH) == PERMIT
    assert evaluate_one(c, ConsentContext("PUBHLTH", "correct")) == DENY


def test_inactive_and_out_of_period_consents_say_nothing():
    assert evaluate_one(consent("c", "p", "deny", status="inactive"), TREAT) == NONE
    expired = {**consent("c", "p", "deny"), "period": {"end": "2020-12-31"}}
    assert evaluate_one(expired, TREAT) == NONE
    future = {**consent("c", "p", "deny"), "period": {"start": "2999-01-01"}}
    assert evaluate_one(future, TREAT) == NONE
    today = datetime.now(timezone.utc).date().isoformat()
    ends_today = {**consent("c", "p", "deny"), "period": {"end": today}}
    assert evaluate_one(ends_today, TREAT) == DENY  # a date end covers the whole day


def test_r4_shape_is_understood():
    r4 = {"resourceType": "Consent", "id": "r4", "status": "active",
          "patient": {"reference": "Patient/p"}, "provision": {"type": "deny"}}
    assert evaluate_one(r4, TREAT) == DENY


def test_actor_restricted_provision_never_grants():
    c = consent("c", "p", "deny", provision=[{
        "actor": [{"reference": {"reference": "Practitioner/x"}}]}])
    assert evaluate_one(c, TREAT) == DENY  # the grant to an unverifiable actor is ignored
    d = consent("d", "p", "permit", provision=[{
        "actor": [{"reference": {"reference": "Practitioner/x"}}]}])
    assert evaluate_one(d, TREAT) == DENY  # a denial to an actor still applies


def test_deny_overrides_and_modes():
    both = [consent("a", "p", "permit"), consent("b", "p", "deny")]
    assert evaluate(both, TREAT).effect == DENY
    assert evaluate([], TREAT, mode="opt-out").effect == NONE
    assert evaluate([], TREAT, mode="opt-in").effect == DENY
    assert evaluate([consent("a", "p", "permit")], TREAT, mode="opt-in").effect == PERMIT


# --------------------------- PDP integration ---------------------------- #
CLIN = Identity("u", "user", "iss", "agent", frozenset({"clinician"}),
                org_units=frozenset({"MORANG00001"}),
                patients=frozenset({"pat-001", "pat-004", "pat-005"}))
STORE = [consent("consent-004", "pat-004", "deny"),
         consent("consent-005", "pat-005", "permit",
                 provision=[{"purpose": _purpose("PUBHLTH")}])]


async def _consents(ids):
    return [c for c in STORE if c["subject"]["reference"].split("/")[1] in ids]


def decide(tool, args, purpose="care-coordination", fetch=_consents, **kw):
    pdp = PolicyDecisionPoint(Policy.load(), fetch_consents=fetch)
    return asyncio.run(pdp.decide(CLIN, tool, args, purpose=purpose, **kw))


def test_named_refusing_patient_is_denied_before_the_call():
    d = decide("fhir_read", {"resource_type": "Patient", "resource_id": "pat-004"})
    assert (d.effect, d.rule) == ("deny", "consent-denied")
    d = decide("patient_everything", {"patient_id": "pat-004"})
    assert d.rule == "consent-denied"
    d = decide("fhir_search", {"resource_type": "Observation", "params": {"patient": "pat-004"}})
    assert d.rule == "consent-denied"


def test_purpose_specific_refusal():
    args = {"resource_type": "Patient", "resource_id": "pat-005"}
    assert decide("fhir_read", args, purpose="clinical-care").effect == PDP_PERMIT
    assert decide("fhir_read", args, purpose="reporting").rule == "consent-denied"


def test_auto_bound_search_drops_refusing_patients_instead_of_failing():
    d = decide("fhir_search", {"resource_type": "Observation"})
    assert d.effect == PDP_PERMIT
    assert d.arguments["params"]["patient"] == "pat-001,pat-005"
    assert d.consent["excluded_from_search"] == 1


def test_unverifiable_consent_denies():
    async def broken(_ids):
        raise ConnectionError("FHIR unreachable")

    d = decide("fhir_read", {"resource_type": "Patient", "resource_id": "pat-001"},
               fetch=broken)
    assert d.rule == "consent-unverifiable"
    d = asyncio.run(PolicyDecisionPoint(Policy.load()).decide(  # no consent source at all
        CLIN, "fhir_read", {"resource_type": "Patient", "resource_id": "pat-001"}))
    assert d.rule == "consent-unverifiable"


def test_break_glass_turns_refusal_into_an_approval_request():
    d = decide("fhir_read", {"resource_type": "Patient", "resource_id": "pat-004"},
               break_glass="Unconscious in ED, needs allergy history now")
    assert d.effect == APPROVAL
    assert d.consent["override"] == "break-glass-requested"
    assert "consent override (break-glass)" in d.approval_reasons[0]


def test_ungated_tiers_and_disabled_consent_skip_the_check():
    d = decide("lookup_concept", {"owner": "IHIMS", "source": "SNOMEDCT", "code": "1"})
    assert d.consent is None
    raw = json.loads(json.dumps(Policy.load().raw))
    raw["consent"]["enabled"] = False
    off = PolicyDecisionPoint(Policy.from_dict(raw), fetch_consents=_consents)
    d = asyncio.run(off.decide(CLIN, "fhir_read",
                               {"resource_type": "Patient", "resource_id": "pat-004"}))
    assert d.effect == PDP_PERMIT and d.consent is None


def test_policy_rejects_bad_consent_configuration():
    raw = json.loads(json.dumps(Policy.load().raw))
    raw["consent"]["mode"] = "sometimes"
    with pytest.raises(Exception, match="consent.mode"):
        Policy.from_dict(raw)


# ------------------------------ end to end ------------------------------ #
def test_e2e_refusal_is_enforced_and_audited(gov):
    res = run(gov, "fhir_read", {"resource_type": "Patient", "resource_id": "pat-004"},
              persona="clin_c")
    assert (res.outcome, res.rule) == ("refused", "consent-denied")
    rec = read_records(gov[1].audit.path)[-1]
    assert rec["rule"] == "consent-denied"
    assert rec["patients"]["requested"] == [gov[1].audit.hash_value("pat-004")]
    assert "pat-004" not in json.dumps(rec)


def test_e2e_inactive_refusal_does_not_block(gov):
    res = run(gov, "fhir_read", {"resource_type": "Patient", "resource_id": "pat-001"},
              persona="clin_c")
    assert res.outcome == "completed"


def test_e2e_withdrawal_takes_effect_on_the_next_call(gov):
    args = {"resource_type": "Patient", "resource_id": "pat-001"}
    assert run(gov, "fhir_read", args, persona="clin_c").outcome == "completed"
    gov[3].fhir.store["Consent"]["consent-001"]["decision"] = "deny"  # patient withdraws
    assert run(gov, "fhir_read", args, persona="clin_c").rule == "consent-denied"


def test_e2e_response_side_withholds_unnamed_refusing_patients(gov):
    """health-admin has unrestricted patient scope, so an unfiltered search
    names nobody; the refusing patient's record is withheld from the result."""
    res = run(gov, "fhir_search", {"resource_type": "Patient"}, persona="admin")
    ids = {r["id"] for r in data(res)}
    assert "pat-004" not in ids and {"pat-001", "pat-005"} <= ids
    assert json.loads(res.text)["_governance"]["records_withheld_consent"] == 1
    single = run(gov, "fhir_read", {"resource_type": "Observation", "resource_id": "obs-005"},
                 persona="admin")
    assert single.rule == "consent-response"


def test_e2e_break_glass_needs_a_human_and_is_audited(gov):
    _, layer, _, _ = gov
    args = {"resource_type": "Patient", "resource_id": "pat-004"}
    why = "Unconscious in emergency; allergy history needed before treatment"
    assert run(gov, "governance_declare_break_glass", {"justification": why},
               persona="clin_c", session="bg").outcome == "completed"
    suspended = run(gov, "fhir_read", args, persona="clin_c", session="bg")
    assert suspended.outcome == "approval_required"
    pending = layer.approvals.get(suspended.approval_id())
    assert any(why in r for r in pending.reasons)  # the approver sees the justification
    approve_as_human(layer, suspended.approval_id())
    done = run(gov, "fhir_read", args, persona="clin_c", session="bg")
    assert done.outcome == "completed"
    rec = [r for r in read_records(layer.audit.path) if r.get("status") == "success"][-1]
    assert rec["consent"]["override"] == "break-glass-approved"
    assert rec["approval"]["approver_verified"] is True
    assert why not in layer.audit.path.read_text()  # justification hashed in the trail


def test_e2e_break_glass_is_refused_for_roles_without_it(gov):
    res = run(gov, "governance_declare_break_glass",
              {"justification": "I would like to see everything please"}, persona="dm")
    assert res.outcome != "completed"
