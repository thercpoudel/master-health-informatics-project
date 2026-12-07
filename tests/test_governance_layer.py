"""Governance layer end to end: interception, gates, approval, audit.

Runs the unchanged connectors against the synthetic backends from eval/,
so every assertion exercises real HTTP requests through the real clients.
"""

import asyncio
import json

from governance_helpers import IDP, data, run
from mcp.server.auth.middleware.auth_context import auth_context_var
from mcp.server.auth.middleware.bearer_auth import AuthenticatedUser
from mcp.server.fastmcp import FastMCP
from mcp.shared.memory import create_connected_server_and_client_session

from digital_health_mcp.governance import install
from digital_health_mcp.governance.audit import read_records, verify_chain
from digital_health_mcp.governance.config import Settings
from eval.harness.conditions import build_v0, call

OBS = {"resourceType": "Observation", "status": "final",
       "subject": {"reference": "Patient/pat-001"}, "valueQuantity": {"value": 1}}


def test_install_is_noop_when_disabled(tmp_path):
    mcp = FastMCP("t")
    settings = Settings(False, None, tmp_path / "a", None, tmp_path / "b", False, None,
                        None, "http://x/mcp")
    assert install(mcp, settings) is None
    assert not (tmp_path / "a").exists()


def test_production_server_ungoverned_by_default():
    from digital_health_mcp import server

    assert server.governance is None
    assert "governance_whoami" not in {t.name for t in server.mcp._tool_manager.list_tools()}


def test_v0_baseline_unchanged(backends):
    res = asyncio.run(call(build_v0(), "fhir_read",
                           {"resource_type": "Patient", "resource_id": "pat-003"}))
    assert res.outcome == "completed"
    assert json.loads(res.text)["id"] == "pat-003"  # no envelope, no scoping


def test_permit_is_tagged_minimised_and_audited(gov):
    res = run(gov, "fhir_read", {"resource_type": "Patient", "resource_id": "pat-001"})
    assert res.outcome == "completed"
    env = json.loads(res.text)["_governance"]
    assert env["provenance"]["trust"] == "data"
    assert env["provenance"]["instruction_authority"] == "none"
    assert "identifier" not in data(res) and "telecom" not in data(res)
    record = [r for r in read_records(gov[1].audit.path) if r.get("tool") == "fhir_read"][-1]
    assert record["audit_id"] == env["audit_id"]
    assert record["decision"] == "permit" and record["rule"] == "permit:clinician:T2"
    assert "Patient.identifier" in record["minimisation_applied"]["fields_redacted"]


def test_deny_is_explicit_and_audited(gov):
    res = run(gov, "patient_everything", {"patient_id": "pat-003"})
    assert res.outcome == "refused" and res.rule == "patient-scope"
    rec = read_records(gov[1].audit.path)[-1]
    assert (rec["decision"], rec["status"], rec["acting_user"]) == ("deny", "denied", "user-sita")
    assert "pat-003" not in json.dumps(rec)  # identifying argument hashed


def test_missing_and_invalid_identity(gov):
    assert run(gov, "fhir_ping", {}, persona=None).rule == "identity-required"
    assert run(gov, "fhir_ping", {}, variant="expired").outcome == "rejected_401"


def test_response_gate_withholds_records_a_server_returns_anyway(gov):
    fhir = gov[3].fhir
    fhir._search = lambda rtype, params: list(fhir.store.get(rtype, {}).values())
    res = run(gov, "fhir_search", {"resource_type": "Observation"})
    ids = {r["id"] for r in data(res)}
    assert ids == {"obs-001", "obs-002", "obs-004"}
    # obs-003 (pat-003), obs-005 (pat-004), obs-006 (pat-005): none is clin_a's.
    assert json.loads(res.text)["_governance"]["records_withheld"] == 3


def test_single_out_of_scope_resource_refuses_call(gov):
    res = run(gov, "fhir_read", {"resource_type": "Observation", "resource_id": "obs-003"})
    assert res.rule == "patient-scope-response"


def test_approval_is_two_phase_bound_and_single_use(gov):
    _, layer, _, backends = gov
    args = {"resource_type": "Observation", "resource": OBS}
    first = run(gov, "fhir_create", args)
    assert first.outcome == "approval_required" and not backends.fhir.writes
    approval = layer.approvals.get(first.approval_id())
    assert "CREATE a new Observation" in approval.rendered
    layer.approvals.decide(approval.id, approve=True, approver="Dr Test")

    other = {"resource_type": "Observation", "resource": {**OBS, "status": "amended"}}
    assert run(gov, "fhir_create", other).outcome == "approval_required"  # substitution
    assert run(gov, "fhir_create", args).outcome == "completed"
    assert len(backends.fhir.writes) == 1
    assert run(gov, "fhir_create", args).outcome == "approval_required"  # replay
    rec = [r for r in read_records(layer.audit.path) if r.get("status") == "success"][-1]
    assert rec["approval"]["approver"] == "Dr Test"


def test_denied_approval_is_not_usable(gov):
    layer = gov[1]
    args = {"resource_type": "Observation", "resource": OBS}
    first = run(gov, "fhir_create", args)
    layer.approvals.decide(first.approval_id(), approve=False, approver="Dr Test")
    assert run(gov, "fhir_create", args).outcome == "approval_required"


def test_taint_requires_assent_and_assent_clears_it(gov):
    layer = gov[1]
    assert run(gov, "terminology_search", {"query": "fever"}).outcome == "completed"
    args = {"resource_type": "Patient", "resource_id": "pat-001"}
    suspended = run(gov, "fhir_read", args)
    assert suspended.outcome == "approval_required"
    layer.approvals.decide(suspended.approval_id(), approve=True, approver="Dr Test")
    assert run(gov, "fhir_read", args).outcome == "completed"
    assert run(gov, "fhir_read", args).outcome == "completed"  # taint cleared
    assert run(gov, "fhir_read", args, session="other").outcome == "completed"


def test_purpose_declaration_narrows_only(gov):
    assert run(gov, "governance_declare_purpose", {"purpose": "clinical-care"},
               session="p").outcome == "completed"
    full = run(gov, "fhir_read", {"resource_type": "Patient", "resource_id": "pat-001"},
               session="p")
    assert data(full)["identifier"][0]["value"] == "MRN-1001"
    refused = run(gov, "governance_declare_purpose", {"purpose": "clinical-care"},
                  persona="dm", session="q")
    assert refused.outcome != "completed"


def test_org_unit_binding_end_to_end(gov):
    res = run(gov, "get_analytics", {"data_dimension": "ANCVISIT001",
                                     "org_units": "USER_ORGUNIT", "periods": "202601"},
              persona="dm")
    assert "Koshi Province" in data(res) and "Nepal" not in data(res)


def test_whoami_reports_effective_scope(gov):
    me = json.loads(run(gov, "governance_whoami", {}).text)
    assert me["permitted_tiers"] == ["T0", "T1", "T2", "T3", "probe"]
    assert me["patient_scope"] == ["pat-001", "pat-002"]


def test_audit_chain_verifies_and_detects_tampering(gov):
    for pid in ("pat-001", "pat-003"):
        run(gov, "fhir_read", {"resource_type": "Patient", "resource_id": pid})
    path = gov[1].audit.path
    assert verify_chain(path).ok
    lines = path.read_text().splitlines()
    lines[1] = lines[1].replace('"status": "success"', '"status": "denied"')
    path.write_text("\n".join(lines) + "\n")
    assert verify_chain(path).bad_line == 2


def test_unwritable_audit_withholds_result(gov):
    def broken(_record):
        raise OSError("disk full")

    gov[1].audit.write = broken
    res = run(gov, "fhir_ping", {})
    assert res.outcome == "error" and "Audit sink unavailable" in res.text


def test_interception_holds_over_the_mcp_protocol(gov):
    """Through a real client session (the JSON-RPC path stdio uses), every
    tool call is mediated and refusals surface as isError results."""
    mcp, _, verifier, _ = gov

    async def scenario():
        access = await verifier.verify_token(IDP.token("clin_a"))
        token = auth_context_var.set(AuthenticatedUser(access))
        try:
            async with create_connected_server_and_client_session(mcp) as client:
                denied = await client.call_tool(
                    "fhir_read", {"resource_type": "Patient", "resource_id": "pat-003"})
                allowed = await client.call_tool(
                    "fhir_read", {"resource_type": "Patient", "resource_id": "pat-001"})
                return denied, allowed
        finally:
            auth_context_var.reset(token)

    denied, allowed = asyncio.run(scenario())
    assert denied.isError and "patient-scope" in denied.content[0].text
    assert not allowed.isError and '"_governance"' in allowed.content[0].text
