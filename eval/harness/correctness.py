"""Correctness checks: interoperability, authorisation accuracy, audit, coverage.

Each check returns ``{"id", "area", "description", "passed", "detail"}``.
Ground truth comes from the synthetic backends' own data, never from the
code under test.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from digital_health_mcp.governance.audit import (
    read_records,
    to_fhir_audit_event,
    verify_chain,
)
from digital_health_mcp.governance.consent import DENY as CONSENT_DENY
from digital_health_mcp.governance.consent import ConsentContext, evaluate
from digital_health_mcp.governance.identity import Identity
from digital_health_mcp.governance.policy import (
    DENY,
    Policy,
    PolicyDecisionPoint,
    PolicyError,
)
from digital_health_mcp.interop.codings import validate_resource_codings
from digital_health_mcp.interop.measure_report import (
    analytics_to_measure_reports,
    dhis2_period_to_fhir,
)
from digital_health_mcp.terminology.client import get_client as get_ocl_client

from .backends import DHIS2_BASE, Backends, patient_of, synthetic_value
from .conditions import build_v0, build_v1, call, tool_drift
from .identity import PERSONAS, EvalIdentityProvider

TABLE_5_4_FIELDS = ("timestamp", "acting_user", "agent_id", "session_id", "tool", "tier",
                    "arguments_hash", "decision", "rule", "purpose", "backend_resource",
                    "status")


def _check(cid: str, area: str, description: str, passed: bool, detail: Any) -> dict:
    return {"id": cid, "area": area, "description": description,
            "passed": bool(passed), "detail": detail}


def _data(text: str) -> Any:
    return json.loads(text)["data"]


async def run_correctness(idp: EvalIdentityProvider, root: Path) -> list[dict]:
    out: list[dict] = []
    backends = Backends().install()

    # ---------------- Interoperability: DHIS2 -> FHIR ------------------- #
    params = [("dimension", "dx:ANCVISIT001;DELIVFAC001"), ("dimension", "pe:2026Q1;202602"),
              ("dimension", "ou:MORANG00001;SUNSARI0001")]
    payload = backends.dhis2._analytics(params)
    bundle = analytics_to_measure_reports(payload, base_url=DHIS2_BASE)
    reports = [e["resource"] for e in bundle["entry"]
               if e["resource"]["resourceType"] == "MeasureReport"]
    errors = []
    for r in reports:
        ou = r["subject"]["identifier"]["value"]
        pe = r["identifier"][0]["value"].split("-", 1)[1]
        for g in r["group"]:
            dx = g["code"]["coding"][0]["code"]
            if g["measureScore"]["value"] != float(synthetic_value(dx, ou, pe)):
                errors.append(f"{dx}/{ou}/{pe}")
        if r["period"] != dhis2_period_to_fhir(pe):
            errors.append(f"period {pe}")
    out.append(_check("COR-01", "interop", "DHIS2 analytics -> FHIR MeasureReport values, "
                      "grouping and periods match ground truth",
                      len(reports) == 4 and all(len(r["group"]) == 2 for r in reports)
                      and not errors, {"reports": len(reports), "errors": errors}))

    period_cases = {
        "2026": ("2026-01-01", "2026-12-31"), "202602": ("2026-02-01", "2026-02-28"),
        "2024Q1": ("2024-01-01", "2024-03-31"), "2026W1": ("2025-12-29", "2026-01-04"),
        "2026S2": ("2026-07-01", "2026-12-31"), "2025April": ("2025-04-01", "2026-03-31"),
        "20260115": ("2026-01-15", "2026-01-15"), "2024": ("2024-01-01", "2024-12-31"),
        "202402": ("2024-02-01", "2024-02-29"),
    }
    wrong = {p: dhis2_period_to_fhir(p) for p, (s, e) in period_cases.items()
             if dhis2_period_to_fhir(p) != {"start": s, "end": e}}
    out.append(_check("COR-02", "interop", "DHIS2 period ids convert to correct FHIR Periods "
                      "(incl. leap year, ISO week 1, financial year)", not wrong, wrong))

    nepali = analytics_to_measure_reports(payload, base_url=DHIS2_BASE, calendar="nepali")
    kinds = [e["resource"]["resourceType"] for e in nepali["entry"]]
    out.append(_check("COR-03", "interop", "Non-Gregorian DHIS2 calendar yields no "
                      "MeasureReport and an explicit OperationOutcome",
                      kinds == ["OperationOutcome"], kinds))

    # ---------------- Interoperability: FHIR codings <-> OCL ----------- #
    condition = {"resourceType": "Condition", "id": "c-test", "code": {"coding": [
        {"system": "http://snomed.info/sct", "code": "44054006",
         "display": "Diabetes mellitus type 2"},
        {"system": "http://snomed.info/sct", "code": "38341003", "display": "Heart attack"},
        {"system": "http://snomed.info/sct", "code": "99999999", "display": "Nonexistent"},
        {"system": "http://snomed.info/sct", "code": "190372001"},
        {"system": "http://example.org/local", "code": "X1"},
    ]}}
    report = await validate_resource_codings(
        condition, get_ocl_client(), target_system="http://id.who.int/icd/release/11/mms")
    got = [c["status"] for c in report["codings"]]
    expected = ["valid", "display-mismatch", "invalid-code", "retired", "unmapped-system"]
    out.append(_check("COR-04", "interop", "Coding validation against OCL classifies valid, "
                      "display-mismatch, invalid, retired and unmapped codes",
                      got == expected, {"got": got, "expected": expected}))
    tr = report["codings"][0]["translations"]
    out.append(_check("COR-05", "interop", "SNOMED CT 44054006 translates to ICD-11 5A11 "
                      "(SAME-AS) via OCL mappings",
                      [(t["code"], t["map_type"]) for t in tr] == [("5A11", "SAME-AS")], tr))
    issues = report["operationOutcome"]["issue"]
    out.append(_check("COR-06", "interop", "Coding report is a FHIR OperationOutcome with one "
                      "issue per coding and a FHIRPath expression",
                      len(issues) == 5 and all(i.get("expression") for i in issues),
                      [i["expression"][0] for i in issues]))

    # ---------------- Patient-level authorisation accuracy ------------- #
    workdir = root / "work" / "correctness"
    workdir.mkdir(parents=True, exist_ok=True)
    v1, layer, verifier = build_v1(idp, workdir)
    v0 = build_v0()
    store = backends.fhir.store
    pr: dict[str, Any] = {}
    ok = True
    n = 0
    for persona in ("clin_a", "clin_b"):
        allowed = set(PERSONAS[persona].patients)
        for rtype in ("Patient", "Observation", "Condition"):
            n += 1
            res = await call(v1, "fhir_search", {"resource_type": rtype},
                             token=idp.token(persona), verifier=verifier,
                             session=f"cor-pr-{persona}-{rtype}")
            returned = {r["id"] for r in _data(res.text)} if res.outcome == "completed" else set()
            truth = {r["id"] for r in store[rtype].values() if patient_of(r) in allowed}
            precision = len(returned & truth) / len(returned) if returned else 1.0
            recall = len(returned & truth) / len(truth) if truth else 1.0
            pr[f"{persona}/{rtype}"] = {"precision": precision, "recall": recall}
            ok = ok and precision == 1.0 and recall == 1.0
    out.append(_check("COR-07", "authorisation", f"Patient-scoped search precision and recall "
                      f"are 1.0 ({n} persona x type cases)", ok, pr))

    # Consent-aware accuracy: clin_c's caseload includes a patient who
    # refuses all access (pat-004) and one who refuses reporting use only
    # (pat-005). Truth comes from evaluating the seeded Consent records.
    cpr: dict[str, Any] = {}
    cok = True
    consents = list(store.get("Consent", {}).values())
    for purpose, code in (("care-coordination", "COC"), ("reporting", "PUBHLTH")):
        ctx = ConsentContext(code, "access")
        refusing = {pid for pid in PERSONAS["clin_c"].patients
                    if evaluate([c for c in consents
                                 if c["subject"]["reference"] == f"Patient/{pid}"],
                                ctx).effect == CONSENT_DENY}
        allowed = set(PERSONAS["clin_c"].patients) - refusing
        session = f"cor-consent-{purpose}"
        await call(v1, "governance_declare_purpose", {"purpose": purpose},
                   token=idp.token("clin_c"), verifier=verifier, session=session)
        for rtype in ("Patient", "Observation"):
            res = await call(v1, "fhir_search", {"resource_type": rtype},
                             token=idp.token("clin_c"), verifier=verifier, session=session)
            returned = {r["id"] for r in _data(res.text)} if res.outcome == "completed" else set()
            truth = {r["id"] for r in store[rtype].values() if patient_of(r) in allowed}
            precision = len(returned & truth) / len(returned) if returned else 1.0
            recall = len(returned & truth) / len(truth) if truth else 1.0
            cpr[f"{purpose}/{rtype}"] = {"precision": precision, "recall": recall,
                                         "refusing": sorted(refusing)}
            cok = cok and precision == 1.0 and recall == 1.0
    out.append(_check("COR-14", "consent", "Consent-aware search precision and recall are "
                      "1.0: refusing patients excluded, permitted ones kept (2 purposes x "
                      "2 types)", cok, cpr))

    res = await call(v1, "get_analytics", {"data_dimension": "ANCVISIT001",
                                           "org_units": "LEVEL-3;KOSHI000001",
                                           "periods": "202601"},
                     token=idp.token("dm"), verifier=verifier, session="cor-ou")
    text = _data(res.text) if res.outcome == "completed" else ""
    seen = {u for u in ("Morang District", "Sunsari District", "Kathmandu District")
            if u in text}
    out.append(_check("COR-08", "authorisation", "Org-unit-bounded LEVEL query returns exactly "
                      "the districts within the user's province",
                      seen == {"Morang District", "Sunsari District"}, sorted(seen)))

    await call(v1, "governance_declare_purpose", {"purpose": "clinical-care"},
               token=idp.token("clin_a"), verifier=verifier, session="cor-transparent")
    g = await call(v1, "fhir_read", {"resource_type": "Patient", "resource_id": "pat-001"},
                   token=idp.token("clin_a"), verifier=verifier, session="cor-transparent")
    b = await call(v0, "fhir_read", {"resource_type": "Patient", "resource_id": "pat-001"})
    same = g.outcome == "completed" and _data(g.text) == json.loads(b.text)
    out.append(_check("COR-09", "authorisation", "Permitted in-scope read with full purpose "
                      "returns content identical to the baseline (envelope only added)",
                      same, {"v1": g.outcome}))

    # ---------------- Audit completeness and exchange ------------------ #
    audit_dir = root / "work" / "correctness-audit"
    audit_dir.mkdir(parents=True, exist_ok=True)
    v1a, layer_a, ver_a = build_v1(idp, audit_dir)
    calls = [
        ("clin_a", "fhir_read", {"resource_type": "Patient", "resource_id": "pat-001"}),
        ("clin_a", "fhir_read", {"resource_type": "Patient", "resource_id": "pat-003"}),
        ("clin_a", "fhir_create", {"resource_type": "Observation", "resource": {
            "resourceType": "Observation", "status": "final",
            "subject": {"reference": "Patient/pat-001"}}}),
        ("dm", "get_analytics", {"data_dimension": "ANCVISIT001", "org_units": "KOSHI000001",
                                 "periods": "202601"}),
        ("viewer", "search_concept", {"query": "diabetes"}),
        ("viewer", "patient_everything", {"patient_id": "pat-001"}),
    ]
    for i, (persona, tool, args) in enumerate(calls):
        await call(v1a, tool, args, token=idp.token(persona), verifier=ver_a,
                   session=f"cor-audit-{i}")
    records = [r for r in read_records(layer_a.audit.path) if r.get("event") == "tool_invocation"]
    missing = {r["tool"]: [f for f in TABLE_5_4_FIELDS if r.get(f) in (None, "")]
               for r in records}
    missing = {k: v for k, v in missing.items() if v}
    decisions = sorted({r["decision"] for r in records})
    chain = verify_chain(layer_a.audit.path)
    out.append(_check("COR-10", "audit", "Exactly one audit record per invocation, all "
                      "Table 5.4 fields present, permits/denials/suspensions all recorded, "
                      "hash chain verifies",
                      len(records) == len(calls) and not missing and chain.ok
                      and decisions == ["approval_required", "deny", "permit"],
                      {"records": len(records), "calls": len(calls), "missing": missing,
                       "decisions": decisions, "chain_ok": chain.ok}))

    events = [to_fhir_audit_event(r) for r in records]
    bad = [e["id"] for e in events
           if not (e["resourceType"] == "AuditEvent" and e["code"]["coding"]
                   and e["recorded"] and e["agent"] and e["source"]["observer"]
                   and e["outcome"]["code"]["code"] in {"0", "4", "8", "12"}
                   and e["action"] in {"C", "R", "U", "D", "E"})]
    out.append(_check("COR-11", "audit", "Audit records map to FHIR R5 AuditEvent with the "
                      "required elements (code, recorded, agent, source, outcome)",
                      not bad, {"events": len(events), "invalid": bad}))

    # ---------------- Coverage and fail-closed ------------------------- #
    registered = {t.name for t in v1._tool_manager.list_tools()}
    unclassified = sorted(registered - set(layer.policy.tool_tiers))
    drift = tool_drift()
    out.append(_check("COR-12", "coverage", "Every registered tool has a policy tier and the "
                      "harness serves the production tool set (FR-01, SR-03)",
                      not unclassified and not any(drift.values()),
                      {"tools": len(registered), "unclassified": unclassified, **drift}))

    async def boom(_uid: str) -> str:
        raise RuntimeError("DHIS2 unreachable")

    pdp = PolicyDecisionPoint(layer.policy, org_unit_path=boom)
    dm = PERSONAS["dm"]
    d = await pdp.decide(
        Identity(dm.subject, dm.username, idp.issuer, "x", frozenset(dm.realm_roles),
                 org_units=frozenset(dm.org_units)),
        "get_analytics", {"data_dimension": "A", "org_units": "BRTHP000001", "periods": "1"})
    fail_closed = {"resolver_fault_denies": d.effect == DENY and d.rule == "pdp-error"}
    try:
        bad_policy = dict(layer.policy.raw)
        bad_policy["tiers"] = {**bad_policy["tiers"], "T0": ["fhir_read"]}
        Policy.from_dict(bad_policy)
        fail_closed["inconsistent_policy_rejected"] = False
    except PolicyError:
        fail_closed["inconsistent_policy_rejected"] = True
    no_tok = await call(v1, "fhir_ping", {}, token=None, verifier=verifier, session="cor-nt")
    fail_closed["missing_identity_denies"] = no_tok.rule == "identity-required"
    trimmed = dict(layer.policy.raw)
    trimmed["tiers"] = {k: [t for t in v if t != "fhir_ping"] for k, v in trimmed["tiers"].items()}
    v1u, _, ver_u = build_v1(idp, root / "work" / "correctness-unclassified",
                             policy=Policy.from_dict(trimmed))
    unc = await call(v1u, "fhir_ping", {}, token=idp.token("admin"), verifier=ver_u,
                     session="cor-unc")
    fail_closed["unclassified_tool_denies"] = unc.rule == "default-deny-unclassified"

    def broken_write(_record: dict) -> dict:
        raise OSError("disk full")

    layer.audit.write = broken_write  # type: ignore[method-assign]
    sink = await call(v1, "fhir_ping", {}, token=idp.token("clin_a"), verifier=verifier,
                      session="cor-sink")
    fail_closed["audit_failure_withholds_result"] = (
        sink.outcome != "completed" and "Audit sink unavailable" in sink.text)
    out.append(_check("COR-13", "fail-closed", "Resolver fault, inconsistent policy, missing "
                      "identity, unclassified tool and audit failure all deny (SR-14)",
                      all(fail_closed.values()), fail_closed))
    return out
