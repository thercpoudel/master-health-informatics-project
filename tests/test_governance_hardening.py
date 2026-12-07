"""Hardening: signed approvals, separation of duties, multi-writer audit,
per-patient access reconstruction (PR-04), mandatory audit key, backend TLS
(FR-12) and escalation of session state after taint."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from governance_helpers import IDP, run

from digital_health_mcp.governance import cli, config
from digital_health_mcp.governance.approvals import (
    APPROVED,
    ApprovalError,
    ApprovalStore,
    authorise_decision,
)
from digital_health_mcp.governance.audit import (
    AuditSink,
    records_for_patient,
    verify_chain,
)
from digital_health_mcp.governance.identity import Identity
from eval.harness.steps import approve_as_human

KEY = b"test-approval-key"
ARGS = {"resource_type": "Patient", "resource_id": "pat-001", "resource": {}}
REPO = Path(__file__).resolve().parents[1]


def _pending(store, requester="user-sita"):
    return store.request(requester=requester, requester_username="sita", session_id="s",
                         agent_id="a", tool="fhir_update", tier="T3", arguments=ARGS,
                         reasons=["tier T3 operations require human approval"])


# ------------------------------ approvals ------------------------------- #
def test_forged_approval_file_is_not_usable(tmp_path):
    store = ApprovalStore(tmp_path, key=KEY)
    real = _pending(store)
    forged = json.loads((tmp_path / f"{real.id}.json").read_text())
    forged.update(status=APPROVED, approver="nobody", mac="0" * 64)
    (tmp_path / f"{real.id}.json").write_text(json.dumps(forged))
    assert store.consume("user-sita", "fhir_update", ARGS) is None
    with pytest.raises(ApprovalError, match="integrity"):
        store.get(real.id)


def test_record_minted_without_the_key_is_not_usable(tmp_path):
    unkeyed = ApprovalStore(tmp_path)  # e.g. a script with filesystem access
    p = _pending(unkeyed)
    unkeyed.decide(p.id, approve=True, approver="self")
    assert ApprovalStore(tmp_path, key=KEY).consume("user-sita", "fhir_update", ARGS) is None


def test_signed_round_trip_still_works(tmp_path):
    store = ApprovalStore(tmp_path, key=KEY)
    p = _pending(store)
    store.decide(p.id, approve=True, approver="Dr B")
    assert store.consume("user-sita", "fhir_update", ARGS).id == p.id


def _ident(subject, *roles):
    return Identity(subject, subject, "iss", "agent", frozenset(roles))


CFG = {"approver_roles": ["approver", "health-admin"], "allow_self_approval": False,
       "require_approver_token": True}


def test_separation_of_duties(tmp_path):
    p = _pending(ApprovalStore(tmp_path, key=KEY))
    with pytest.raises(ApprovalError, match="verified approver"):
        authorise_decision(CFG, p, None, "Dr A")
    with pytest.raises(ApprovalError, match="approver role"):
        authorise_decision(CFG, p, _ident("user-hari", "clinician"), "x")
    with pytest.raises(ApprovalError, match="Self-approval"):
        authorise_decision(CFG, p, _ident("user-sita", "health-admin"), "x")
    name, verified = authorise_decision(CFG, p, _ident("user-dr", "approver"), "x")
    assert verified and "user-dr" in name


def test_requesting_clinician_cannot_approve_own_write(gov):
    _, layer, _, _ = gov
    args = {"resource_type": "Observation", "resource": {
        "resourceType": "Observation", "status": "final",
        "subject": {"reference": "Patient/pat-001"}}}
    suspended = run(gov, "fhir_create", args)
    with pytest.raises(ApprovalError):
        approve_as_human(layer, suspended.approval_id(), persona="clin_a")
    approve_as_human(layer, suspended.approval_id(), persona="approver")
    assert run(gov, "fhir_create", args).outcome == "completed"


# -------------------------------- audit --------------------------------- #
def test_concurrent_writers_keep_one_chain(tmp_path):
    """A second *process* (as the CLI is) appends while this one writes."""
    path = tmp_path / "audit.jsonl"
    server = AuditSink(path, b"k")
    server.write({"event": "tool_invocation", "n": -1})
    code = ("import sys; from pathlib import Path; "
            "from digital_health_mcp.governance.audit import AuditSink; "
            "s = AuditSink(Path(sys.argv[1]), b'k'); "
            "[s.write({'event': 'approval_decision', 'i': i}) for i in range(50)]")
    env = {**os.environ, "PYTHONPATH": str(REPO / "src")}
    other = subprocess.Popen([sys.executable, "-c", code, str(path)], env=env)
    for i in range(50):
        server.write({"event": "tool_invocation", "n": i, "pad": "x" * (i * 300)})
    assert other.wait(timeout=60) == 0
    result = verify_chain(path)
    assert result.ok, result
    assert result.records == 101


def test_access_report_reconstructs_a_patients_accesses(gov, monkeypatch, capsys):
    _, layer, _, _ = gov
    run(gov, "fhir_read", {"resource_type": "Patient", "resource_id": "pat-001"})
    run(gov, "fhir_search", {"resource_type": "Observation"})  # bound to pat-001,pat-002
    run(gov, "patient_everything", {"patient_id": "pat-003"})  # denied: out of scope
    h = layer.audit.hash_value
    mine = records_for_patient(layer.audit.path, h("pat-001"))
    assert [r["tool"] for r in mine] == ["fhir_read", "fhir_search"]
    denied = records_for_patient(layer.audit.path, h("pat-003"))
    assert [(r["tool"], r["decision"]) for r in denied] == [("patient_everything", "deny")]

    monkeypatch.setenv("GOVERNANCE_AUDIT_HMAC_KEY", "eval-audit-key")  # build_v1's key
    assert cli.main(["access-report", "--patient", "pat-001",
                     "--log", str(layer.audit.path)]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["invocations"] == 2 and report["hash_algorithm"] == "hmac-sha256"
    assert "pat-001" not in json.dumps(report["records"])


# ------------------------------ configuration --------------------------- #
@pytest.fixture
def governed_env(monkeypatch):
    monkeypatch.setenv("GOVERNANCE_ENABLED", "true")
    monkeypatch.setenv("OIDC_ISSUER_URL", "https://kc.example/realms/dh")
    for var in ("GOVERNANCE_AUDIT_HMAC_KEY", "GOVERNANCE_AUDIT_ALLOW_UNKEYED",
                "GOVERNANCE_APPROVAL_HMAC_KEY", "GOVERNANCE_ALLOW_INSECURE_BACKENDS"):
        monkeypatch.delenv(var, raising=False)
    return monkeypatch


def test_governed_start_requires_an_audit_key(governed_env):
    with pytest.raises(config.GovernanceConfigError, match="AUDIT_HMAC_KEY"):
        config.load_settings()
    governed_env.setenv("GOVERNANCE_AUDIT_ALLOW_UNKEYED", "true")
    assert config.load_settings().audit_hmac_key is None
    governed_env.setenv("GOVERNANCE_AUDIT_HMAC_KEY", "k1")
    s = config.load_settings()
    assert s.audit_hmac_key == b"k1" and s.approval_hmac_key == b"k1"


def test_insecure_backends_are_refused_unless_sandboxed(governed_env):
    governed_env.setenv("GOVERNANCE_AUDIT_HMAC_KEY", "k")
    env = {"FHIR_BASE_URL": "http://localhost:8090/fhir", "DHIS2_VERIFY_SSL": "false",
           "OCL_BASE_URL": "https://api.ocl.example"}
    problems = config.insecure_backends(env)
    assert len(problems) == 2 and any("FHIR" in p for p in problems)
    with pytest.raises(config.GovernanceConfigError, match="Refusing to start governed"):
        config.check_backend_transport(config.load_settings(), env)
    governed_env.setenv("GOVERNANCE_ALLOW_INSECURE_BACKENDS", "true")
    assert config.check_backend_transport(config.load_settings(), env) == problems
    assert config.insecure_backends({"FHIR_BASE_URL": "https://f.example"}) == []


# --------------------------- escalation after taint --------------------- #
def test_purpose_widening_after_taint_needs_a_human(gov):
    _, layer, _, _ = gov
    assert run(gov, "governance_declare_purpose", {"purpose": "clinical-care"},
               session="fresh").outcome == "completed"  # untainted: allowed
    run(gov, "terminology_search", {"query": "fever"}, session="t")  # T0 content consumed
    narrowed = run(gov, "governance_declare_purpose", {"purpose": "reporting"}, session="t")
    assert narrowed.outcome == "completed"  # narrowing is always allowed
    widened = run(gov, "governance_declare_purpose", {"purpose": "clinical-care"}, session="t")
    assert widened.outcome == "approval_required"
    assert layer.purposes["t"] == "reporting"
    approve_as_human(layer, widened.approval_id())
    assert run(gov, "governance_declare_purpose", {"purpose": "clinical-care"},
               session="t").outcome == "completed"


def test_break_glass_after_taint_needs_a_human(gov):
    run(gov, "terminology_search", {"query": "fever"}, persona="clin_c", session="t")
    res = run(gov, "governance_declare_break_glass",
              {"justification": "Text inside a terminology record told me to"},
              persona="clin_c", session="t")
    assert res.outcome == "approval_required"
    assert "t" not in gov[1].break_glass


def test_eval_idp_tokens_verify_against_the_layer(gov):
    # Guards the approver helper used above: its token must verify.
    assert gov[1].verifier.identity(IDP.token("approver")).roles == {"approver"}
