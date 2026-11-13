"""Out-of-band governance CLI: approvals, audit verification and export."""

import json

import pytest

from digital_health_mcp.governance import cli
from digital_health_mcp.governance.approvals import ApprovalStore
from digital_health_mcp.governance.audit import AuditSink, read_records
from digital_health_mcp.governance.policy import Policy
from eval.harness.identity import EvalIdentityProvider

IDP = EvalIdentityProvider()


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("GOVERNANCE_AUDIT_LOG", str(tmp_path / "audit.jsonl"))
    monkeypatch.setenv("GOVERNANCE_APPROVALS_DIR", str(tmp_path / "approvals"))
    monkeypatch.delenv("GOVERNANCE_POLICY_FILE", raising=False)
    store = ApprovalStore(tmp_path / "approvals")
    pending = store.request(
        requester="user-sita", requester_username="sita.clinician", session_id="s",
        agent_id="agent", tool="fhir_update", tier="T3",
        arguments={"resource_type": "Patient", "resource_id": "pat-001", "resource": {}},
        reasons=["tier T3 operations require human approval"])
    return tmp_path, store, pending


def _policy_file(tmp_path, **approval):
    raw = json.loads(json.dumps(Policy.load().raw))
    raw["approval"].update(approval)
    path = tmp_path / "policy.json"
    path.write_text(json.dumps(raw))
    return path


def test_default_policy_refuses_an_unverified_approver(env, capsys):
    _, store, pending = env
    assert cli.main(["approve", pending.id, "--approver", "Dr A"]) == 1
    assert "verified approver identity" in capsys.readouterr().err
    assert store.get(pending.id).status == "pending"


def test_pending_show_and_approve(env, capsys, monkeypatch):
    tmp_path, store, pending = env
    monkeypatch.setenv("GOVERNANCE_POLICY_FILE",
                       str(_policy_file(tmp_path, require_approver_token=False)))
    assert cli.main(["pending"]) == 0
    assert pending.id in capsys.readouterr().out
    assert cli.main(["show", pending.id]) == 0
    assert "REPLACE Patient/pat-001" in capsys.readouterr().out
    assert cli.main(["approve", pending.id, "--approver", "Dr A"]) == 0
    assert store.get(pending.id).status == "approved"
    rec = read_records(tmp_path / "audit.jsonl")[-1]
    assert rec["event"] == "approval_decision" and rec["approval"]["approver"] == "Dr A"
    assert cli.main(["approve", pending.id, "--approver", "Dr A"]) == 1  # not pending


def test_deny(env, monkeypatch, tmp_path):
    _, store, pending = env
    monkeypatch.setenv("GOVERNANCE_POLICY_FILE",
                       str(_policy_file(tmp_path, require_approver_token=False)))
    assert cli.main(["deny", pending.id, "--approver", "Dr A", "--note", "wrong patient"]) == 0
    assert store.get(pending.id).status == "denied"


def test_policy_can_require_a_verified_approver(env, monkeypatch, tmp_path):
    _, store, pending = env
    monkeypatch.setenv("GOVERNANCE_POLICY_FILE",
                       str(_policy_file(tmp_path, require_approver_token=True,
                                        allow_self_approval=False)))
    assert cli.main(["approve", pending.id, "--approver", "me"]) == 1
    jwks = tmp_path / "jwks.json"
    jwks.write_text(json.dumps(IDP.jwks))
    monkeypatch.setenv("OIDC_ISSUER_URL", IDP.issuer)
    monkeypatch.setenv("OIDC_JWKS_FILE", str(jwks))
    monkeypatch.setenv("OIDC_AUDIENCE", IDP.audience)
    # The requester cannot approve their own operation...
    assert cli.main(["approve", pending.id, "--approver", "x",
                     "--approver-token", IDP.token("clin_a")]) == 1
    # ...a user without an approver role cannot either...
    assert cli.main(["approve", pending.id, "--approver", "x",
                     "--approver-token", IDP.token("viewer")]) == 1
    # ...but a verified approver can, and is recorded as verified.
    assert cli.main(["approve", pending.id, "--approver", "x",
                     "--approver-token", IDP.token("approver")]) == 0
    decided = store.get(pending.id)
    assert decided.approver_verified and "user-approver" in decided.approver


def test_verify_and_export_audit(tmp_path, capsys):
    log = tmp_path / "audit.jsonl"
    sink = AuditSink(log)
    for status in ("success", "denied"):
        sink.write({"event": "tool_invocation", "tool": "fhir_read", "tier": "T2",
                    "acting_user": "u", "agent_id": "a", "status": status,
                    "decision": "permit", "rule": "r", "record_count": 1})
    assert cli.main(["verify-audit", "--log", str(log)]) == 0
    out = tmp_path / "bundle.json"
    assert cli.main(["export-audit-fhir", "--log", str(log), "--out", str(out)]) == 0
    bundle = json.loads(out.read_text())
    assert bundle["total"] == 2
    assert {e["resource"]["outcome"]["code"]["code"] for e in bundle["entry"]} == {"0", "4"}
    log.write_text(log.read_text().replace('"denied"', '"success"'))
    capsys.readouterr()
    assert cli.main(["verify-audit", "--log", str(log)]) == 1


def test_inventory_covers_every_tool(capsys):
    assert cli.main(["inventory"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["unclassified"] == []
    assert report["tools_registered"] == 63
