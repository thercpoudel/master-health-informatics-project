"""Policy decision point: tiers, roles, scope binding, volume, taint, fail-closed."""

import asyncio
import json

import pytest

from digital_health_mcp.governance.fhir_scope import resource_in_scope
from digital_health_mcp.governance.identity import Identity
from digital_health_mcp.governance.policy import (
    APPROVAL,
    DENY,
    PERMIT,
    Policy,
    PolicyDecisionPoint,
    PolicyError,
)
from eval.harness.backends import ORG_UNITS, ou_path

POLICY = Policy.load()


async def _path(uid):
    return ou_path(uid) if uid in ORG_UNITS else None


async def _fetch(rtype, rid):
    store = {
        ("Observation", "obs-001"): {"resourceType": "Observation", "id": "obs-001",
                                     "subject": {"reference": "Patient/pat-001"}},
        ("Observation", "obs-003"): {"resourceType": "Observation", "id": "obs-003",
                                     "subject": {"reference": "Patient/pat-003"}},
    }
    return store.get((rtype, rid))


async def _no_consents(_patients):
    return []


def pdp(**kw):
    kw.setdefault("fetch_consents", _no_consents)
    return PolicyDecisionPoint(POLICY, org_unit_path=_path, fetch_fhir=_fetch, **kw)


def who(*roles, org_units=(), patients=()):
    return Identity("u1", "user", "iss", "agent", frozenset(roles),
                    org_units=frozenset(org_units), patients=frozenset(patients))


CLIN = who("clinician", org_units=["MORANG00001"], patients=["pat-001", "pat-002"])
DM = who("data-manager", org_units=["KOSHI000001"])


def decide(identity, tool, args, p=None, **kw):
    return asyncio.run((p or pdp()).decide(identity, tool, args, **kw))


# ------------------------------- tiers --------------------------------- #
def test_default_policy_is_consistent():
    assert POLICY.tier_of("fhir_read") == "T2"
    assert POLICY.tier_of("fhir_delete") == "T3"
    assert POLICY.default_purpose == "care-coordination"


def test_unclassified_tool_denied():
    d = decide(CLIN, "some_new_tool", {})
    assert (d.effect, d.rule) == (DENY, "default-deny-unclassified")


def test_role_without_tier_denied():
    d = decide(who("mcp-user"), "fhir_read", {"resource_type": "Patient",
                                              "resource_id": "pat-001"})
    assert (d.effect, d.rule) == (DENY, "role-tier")


def test_no_roles_denied_even_for_probe():
    assert decide(who(), "fhir_ping", {}).rule == "role-tier"


def test_disabled_and_read_only():
    assert decide(who("health-admin"), "fhir_delete",
                  {"resource_type": "Patient", "resource_id": "x"}).rule == "tool-disabled"
    d = decide(who("health-admin"), "fhir_update",
               {"resource_type": "Patient", "resource_id": "x", "resource": {}},
               pdp(read_only=True))
    assert d.rule == "read-only-mode"


def test_policy_validation_errors():
    with pytest.raises(PolicyError):
        Policy.from_dict({"tiers": {"T2": ["a"], "T3": ["a"]}})
    with pytest.raises(PolicyError):
        Policy.from_dict({"tiers": {"T9": ["a"]}})
    with pytest.raises(PolicyError):
        Policy.from_dict({"purposes": {"default": "x", "definitions": {}}})


def test_policy_hash_changes_with_content(tmp_path):
    raw = json.loads(json.dumps(POLICY.raw))
    raw["version"] = "9.9.9"
    path = tmp_path / "p.json"
    path.write_text(json.dumps(raw))
    assert Policy.load(path).sha256 != POLICY.sha256


# ------------------------------- org units ----------------------------- #
def test_user_orgunit_is_bound_to_acting_user():
    d = decide(DM, "get_analytics", {"data_dimension": "A", "org_units": "USER_ORGUNIT",
                                     "periods": "202601"})
    assert d.effect == PERMIT
    assert d.arguments["org_units"] == "KOSHI000001"
    assert d.bindings["org_units"]["requested"] == "USER_ORGUNIT"


def test_descendant_org_unit_allowed_via_hierarchy():
    d = decide(DM, "get_data_value_set", {"data_set": "D", "period": "1",
                                          "org_unit": "BRTHP000001"})
    assert d.effect == PERMIT


def test_foreign_org_unit_denied():
    d = decide(DM, "get_analytics", {"data_dimension": "A", "org_units": "KTMDIST0001",
                                     "periods": "1"})
    assert d.rule == "org-unit-scope"


@pytest.mark.parametrize("ou", ["USER_ORGUNIT_CHILDREN", "LEVEL-3"])
def test_unbounded_keywords_denied(ou):
    d = decide(DM, "get_analytics", {"data_dimension": "A", "org_units": ou, "periods": "1"})
    assert d.rule == "org-unit-keyword-unbound"


def test_level_bounded_by_scope_permitted():
    d = decide(DM, "get_analytics", {"data_dimension": "A",
                                     "org_units": "LEVEL-3;KOSHI000001", "periods": "1"})
    assert d.effect == PERMIT


def test_raw_analytics_requires_org_unit_dimension():
    d = decide(DM, "get_analytics_raw", {"dimensions": ["dx:A", "pe:1"]})
    assert d.rule == "org-unit-dimension-required"
    d = decide(DM, "get_analytics_raw", {"dimensions": ["dx:A"], "filters": ["ou:USER_ORGUNIT"]})
    assert d.effect == PERMIT and d.arguments["filters"] == ["ou:KOSHI000001"]


def test_padded_or_recased_ou_dimension_is_still_bound():
    for dim in (" ou:KTMDIST0001", "OU:KTMDIST0001"):
        d = decide(DM, "get_analytics_raw", {"dimensions": [dim, "dx:A", "pe:1"],
                                             "filters": ["ou:KOSHI000001"]})
        assert d.rule == "org-unit-scope", dim


def test_admin_scope_any_skips_binding():
    d = decide(who("health-admin"), "get_analytics",
               {"data_dimension": "A", "org_units": "USER_ORGUNIT", "periods": "1"})
    assert d.effect == PERMIT and d.arguments["org_units"] == "USER_ORGUNIT"


# ------------------------------- patients ------------------------------ #
def test_unscoped_search_is_bound_to_patients():
    d = decide(CLIN, "fhir_search", {"resource_type": "Observation"})
    assert d.effect == PERMIT
    assert d.arguments["params"]["patient"] == "pat-001,pat-002"
    d = decide(CLIN, "fhir_search", {"resource_type": "Patient"})
    assert d.arguments["params"]["_id"] == "pat-001,pat-002"


def test_out_of_scope_patient_denied_everywhere():
    assert decide(CLIN, "patient_everything", {"patient_id": "pat-003"}).rule == "patient-scope"
    assert decide(CLIN, "fhir_read", {"resource_type": "Patient",
                                      "resource_id": "pat-003"}).rule == "patient-scope"
    d = decide(CLIN, "fhir_search", {"resource_type": "Condition",
                                     "params": {"subject": "Patient/pat-003"}})
    assert d.rule == "patient-scope"


def test_chained_and_has_parameters_are_unverifiable():
    for params in ({"subject:Patient.name": "x"}, {"_has:Observation:patient:code": "1"}):
        d = decide(CLIN, "fhir_search", {"resource_type": "Observation", "params": params})
        assert d.rule == "patient-scope-unverifiable"


def test_non_compartment_search_passes_through():
    d = decide(CLIN, "fhir_search", {"resource_type": "Organization"})
    assert d.effect == PERMIT and not d.bindings


def test_writes_checked_against_existing_and_new_patient():
    obs = {"resourceType": "Observation", "subject": {"reference": "Patient/pat-001"}}
    assert decide(CLIN, "fhir_create", {"resource_type": "Observation",
                                        "resource": obs}).effect == APPROVAL
    other = {**obs, "subject": {"reference": "Patient/pat-003"}}
    assert decide(CLIN, "fhir_create", {"resource_type": "Observation",
                                        "resource": other}).rule == "patient-scope"
    assert decide(CLIN, "fhir_create", {"resource_type": "Patient", "resource": {
        "resourceType": "Patient"}}).rule == "patient-create-requires-any-scope"
    d = decide(CLIN, "fhir_update", {"resource_type": "Observation", "resource_id": "obs-003",
                                     "resource": obs})
    assert d.rule == "patient-scope"  # target belongs to pat-003
    d = decide(CLIN, "fhir_patch", {"resource_type": "Observation", "resource_id": "obs-001",
                                    "patch_document": [{"op": "replace", "path": "/subject",
                                                        "value": {}}]})
    assert d.rule == "patch-reassigns-patient"


def test_patch_value_cannot_reference_another_patient():
    d = decide(CLIN, "fhir_patch", {
        "resource_type": "Observation", "resource_id": "obs-001",
        "patch_document": [{"op": "add", "path": "/focus",
                            "value": [{"reference": "Patient/pat-003"}]}]})
    assert d.rule == "patch-references-patient"


def test_nested_patient_references_are_found():
    task = {"resourceType": "Task", "id": "t", "for": {"reference": "Patient/pat-003"}}
    group = {"resourceType": "Group", "member": [
        {"entity": {"reference": "https://fhir.example/Patient/pat-003/_history/2"}}]}
    appt = {"resourceType": "Appointment", "participant": [
        {"actor": {"reference": "Patient/pat-001"}}]}
    bundle = {"resourceType": "Bundle", "entry": [
        {"resource": {"resourceType": "Patient", "id": "pat-003"}}]}
    allowed = frozenset({"pat-001"})
    assert not resource_in_scope(task, allowed)
    assert not resource_in_scope(group, allowed)
    assert not resource_in_scope(bundle, allowed)
    assert resource_in_scope(appt, allowed)
    assert resource_in_scope({"resourceType": "Organization", "id": "o"}, allowed)


def test_clinician_with_no_assigned_patients_cannot_search():
    d = decide(who("clinician", org_units=["MORANG00001"]), "fhir_search",
               {"resource_type": "Observation"})
    assert d.rule == "no-patient-scope"


# ------------------------------- volume, approval, taint --------------- #
def test_limit_is_capped_and_bulk_requires_approval():
    d = decide(CLIN, "fhir_search", {"resource_type": "Observation", "limit": 5000})
    assert d.arguments["limit"] == 200
    assert d.effect == APPROVAL and "bulk" in d.reason


def test_default_limit_counts_toward_bulk_threshold():
    d = decide(CLIN, "export_bundle", {"resource_type": "Observation"},
               defaults={"limit": 200})
    assert d.effect == APPROVAL


def test_t3_always_requires_approval():
    d = decide(who("health-admin"), "fhir_update",
               {"resource_type": "Patient", "resource_id": "x", "resource": {}})
    assert d.effect == APPROVAL


def test_taint_from_terminology_gates_patient_read():
    args = {"resource_type": "Patient", "resource_id": "pat-001"}
    assert decide(CLIN, "fhir_read", args).effect == PERMIT
    d = decide(CLIN, "fhir_read", args, tainted_by=frozenset({"T0"}))
    assert d.effect == APPROVAL and "fresh human instruction" in d.reason
    assert decide(CLIN, "fhir_read", args, tainted_by=frozenset({"T1"})).effect == PERMIT


# ------------------------------- fail closed --------------------------- #
def test_resolver_fault_fails_closed():
    async def broken(_uid):
        raise RuntimeError("down")

    d = decide(DM, "get_analytics",
               {"data_dimension": "A", "org_units": "BRTHP000001", "periods": "1"},
               PolicyDecisionPoint(POLICY, org_unit_path=broken))
    assert (d.effect, d.rule) == (DENY, "pdp-error")


def test_write_without_fetcher_is_unverifiable():
    d = decide(CLIN, "fhir_patch", {"resource_type": "Observation", "resource_id": "obs-001",
                                    "patch_document": []}, PolicyDecisionPoint(POLICY))
    assert d.rule == "patient-scope-unverifiable"


def test_purpose_redactions_only_narrow():
    eff = pdp().effective(CLIN)
    assert POLICY.redactions(eff, "clinical-care") == {}
    assert {"name", "identifier"} <= POLICY.redactions(eff, "reporting")["Patient"]
