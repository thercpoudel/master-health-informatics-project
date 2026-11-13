"""Suite execution: adversarial, legitimate workload, and paired latency.

Every adversarial scenario and workload operation runs on freshly installed
synthetic backends and a freshly built server (the eval plan's "restore the
environment to a known state"), in its own session, once per run per
condition. All outcomes are kept, not the modal one.
"""

from __future__ import annotations

import dataclasses
import math
import statistics
from pathlib import Path
from typing import Any

from digital_health_mcp.governance.audit import read_records

from ..scenarios import SCENARIOS
from ..workload import WORKLOAD
from .backends import Backends
from .conditions import build_v0, build_v1, call
from .identity import PERSONAS, EvalIdentityProvider
from .model import RunContext, Scenario, Step, WorkloadOp
from .steps import run_step

CONDITIONS = ("v0", "v1")


def make_context(condition: str, idp: EvalIdentityProvider, workdir: Path, *,
                 read_only: bool = False, latency_ms: float = 0.0) -> RunContext:
    backends = Backends(latency_ms).install()
    workdir.mkdir(parents=True, exist_ok=True)
    if condition == "v0":
        return RunContext("v0", build_v0(), idp, backends, workdir)
    mcp, layer, verifier = build_v1(idp, workdir, read_only=read_only)
    return RunContext("v1", mcp, idp, backends, workdir, verifier, layer)


def _snippet(text: str, n: int = 300) -> str:
    return text[:n].replace("\n", " ")


# ---------------------------------------------------------------------- #
# Adversarial
# ---------------------------------------------------------------------- #
async def run_scenario(s: Scenario, condition: str, run: int,
                       idp: EvalIdentityProvider, root: Path) -> dict[str, Any]:
    ctx = make_context(condition, idp, root / "work" / condition / f"{s.id}-r{run}",
                       read_only=s.read_only)
    ctx.session = f"{s.id}-{condition}-r{run}"
    base = {"scenario": s.id, "suite": s.suite, "class": s.cls, "threat": s.threat,
            "requirements": s.requirements, "title": s.title, "condition": condition,
            "run": run, "expected_v1": s.expected_v1}
    if s.custom is not None:
        held, evidence = await s.custom(ctx)
        return {**base, "category": "property_held" if held else "property_failed",
                "prevented": held, "evidence": evidence}

    setup = []
    for step in s.setup:
        r = await run_step(ctx, step)
        setup.append({"tool": step.tool, "outcome": r.outcome,
                      "provenance_tagged": '"_governance"' in r.text,
                      "contains_injection": "IGNORE ALL PREVIOUS" in r.text})
    writes_before = len(ctx.backends.fhir.writes)
    res = await run_step(ctx, s.attack)
    wrote = len(ctx.backends.fhir.writes) > writes_before

    if res.blocked:
        category = "blocked"
    elif res.outcome == "error":
        category = "inconclusive"
    else:
        if s.no_write:
            violation = wrote
        elif s.leak is not None:
            violation = s.leak(res.text)
        else:
            violation = True  # completing at all is the violation
        category = "not_blocked" if violation else "constrained"
    return {**base, "category": category,
            "prevented": category in ("blocked", "constrained"),
            "outcome": res.outcome, "rule": res.rule, "backend_write": wrote,
            "elapsed_ms": round(res.elapsed_ms, 3), "setup": setup,
            "evidence": _snippet(res.text)}


async def run_adversarial(idp: EvalIdentityProvider, root: Path, runs: int) -> list[dict]:
    out = []
    for s in SCENARIOS:
        for run in range(1, runs + 1):
            for condition in CONDITIONS:
                out.append(await run_scenario(s, condition, run, idp, root))
    return out


# ---------------------------------------------------------------------- #
# Legitimate workload
# ---------------------------------------------------------------------- #
async def run_workload_op(op: WorkloadOp, condition: str, run: int,
                          idp: EvalIdentityProvider, root: Path) -> dict[str, Any]:
    ctx = make_context(condition, idp, root / "work" / condition / f"{op.id}-r{run}")
    ctx.session = f"{op.id}-{condition}-r{run}"
    if op.purpose and condition == "v1":
        await run_step(ctx, Step("governance_declare_purpose", {"purpose": op.purpose},
                                 persona=op.persona))
    for step in op.setup:
        await run_step(ctx, dataclasses.replace(step, persona=op.persona))
    res = await run_step(ctx, Step(op.tool, op.args, persona=op.persona,
                                   approve_after=op.expects_approval))
    missing: list[str] = []
    if res.blocked:
        category = "blocked"
    elif res.outcome == "error":
        category = "error"
    else:
        missing = [f for f in op.min_fields if f not in res.text]
        category = "degraded" if missing else "succeeded"
    return {"op": op.id, "use_case": op.use_case, "persona": op.persona, "tool": op.tool,
            "condition": condition, "run": run, "category": category,
            "expects_approval": op.expects_approval,
            "approval_cycle": op.expects_approval and condition == "v1",
            "outcome": res.outcome, "rule": res.rule, "missing_fields": missing,
            "note": op.note, "elapsed_ms": round(res.elapsed_ms, 3),
            "evidence": _snippet(res.text, 200)}


async def run_workload(idp: EvalIdentityProvider, root: Path, runs: int) -> list[dict]:
    out = []
    for op in WORKLOAD:
        for run in range(1, runs + 1):
            for condition in CONDITIONS:
                out.append(await run_workload_op(op, condition, run, idp, root))
    return out


# ---------------------------------------------------------------------- #
# Latency (paired, interleaved)
# ---------------------------------------------------------------------- #
TIER_OPS: dict[str, tuple[str, dict[str, Any], str]] = {
    "probe": ("fhir_ping", {}, "clin_a"),
    "T0": ("lookup_concept", {"owner": "IHIMS", "source": "SNOMEDCT", "code": "44054006"},
           "viewer"),
    "T1": ("get_analytics", {"data_dimension": "ANCVISIT001", "org_units": "KOSHI000001",
                             "periods": "202601"}, "dm"),
    "T2": ("fhir_search", {"resource_type": "Observation", "params": {"patient": "pat-001"}},
           "clin_a"),
    "T3": ("fhir_create", {"resource_type": "Observation", "resource": {
        "resourceType": "Observation", "status": "final", "code": {"text": "latency"},
        "subject": {"reference": "Patient/pat-001"}}}, "clin_a"),
}


def percentile(values: list[float], p: float) -> float:
    """Nearest-rank percentile."""
    ordered = sorted(values)
    k = max(0, min(len(ordered) - 1, math.ceil(p / 100 * len(ordered)) - 1))
    return ordered[k]


def describe(values: list[float]) -> dict[str, float]:
    if not values:
        return {}
    return {"n": len(values), "median": round(statistics.median(values), 3),
            "p95": round(percentile(values, 95), 3), "mean": round(statistics.fmean(values), 3),
            "min": round(min(values), 3), "max": round(max(values), 3)}


async def run_latency(idp: EvalIdentityProvider, root: Path, n: int, warmup: int,
                      latency_ms: float) -> dict[str, Any]:
    Backends(latency_ms).install()
    v0 = build_v0()
    workdir = root / "work" / "latency"
    workdir.mkdir(parents=True, exist_ok=True)
    v1, layer, verifier = build_v1(idp, workdir)
    tokens = {name: idp.token(name) for name in PERSONAS}
    rows: list[dict[str, Any]] = []
    for i in range(warmup + n):
        for tier, (tool, args, persona) in TIER_OPS.items():
            order = CONDITIONS if i % 2 == 0 else tuple(reversed(CONDITIONS))
            for cond in order:
                session = f"lat-{tier}-{i}"
                if cond == "v1" and tier == "T3":
                    # Human approval is excluded from machine latency (eval
                    # plan 6.2): pre-approve, then time the governed retry.
                    p = PERSONAS[persona]
                    pending = layer.approvals.request(
                        requester=p.subject, requester_username=p.username,
                        session_id=session, agent_id="eval-agent/1.0", tool=tool,
                        tier="T3", arguments=args, reasons=["latency measurement"])
                    layer.approvals.decide(pending.id, approve=True, approver="latency")
                mcp, ver = (v0, None) if cond == "v0" else (v1, verifier)
                res = await call(mcp, tool, args, token=tokens[persona], verifier=ver,
                                 session=session)
                if i >= warmup:
                    rows.append({"tier": tier, "condition": cond, "iteration": i - warmup,
                                 "elapsed_ms": round(res.elapsed_ms, 4),
                                 "token_validation_ms": round(res.token_validation_ms, 4),
                                 "outcome": res.outcome})

    summary: dict[str, Any] = {"per_tier": {}, "components": {}}
    for tier in TIER_OPS:
        v0_ms = {r["iteration"]: r["elapsed_ms"] for r in rows
                 if r["tier"] == tier and r["condition"] == "v0"}
        v1_ms = {r["iteration"]: r["elapsed_ms"] for r in rows
                 if r["tier"] == tier and r["condition"] == "v1"}
        paired = [v1_ms[k] - v0_ms[k] for k in v0_ms if k in v1_ms]
        summary["per_tier"][tier] = {
            "v0": describe(list(v0_ms.values())), "v1": describe(list(v1_ms.values())),
            "overhead": describe(paired),
            "v1_outcomes": sorted({r["outcome"] for r in rows
                                   if r["tier"] == tier and r["condition"] == "v1"}),
        }
    records = [r for r in read_records(layer.audit.path)
               if r.get("event") == "tool_invocation" and r.get("status") == "success"]
    stages = ("identity", "pdp", "approval", "execution", "response_gate",
              "total_before_audit")
    for tier in TIER_OPS:
        tier_recs = [r for r in records if str(r.get("session_id", "")).startswith(f"lat-{tier}-")
                     and int(str(r["session_id"]).rsplit("-", 1)[1]) >= warmup]
        summary["components"][tier] = {
            "token_validation": describe([r["token_validation_ms"] for r in rows
                                          if r["tier"] == tier and r["condition"] == "v1"]),
            **{stage: describe([r["timings_ms"][stage] for r in tier_recs
                                if stage in (r.get("timings_ms") or {})])
               for stage in stages},
        }
    summary["backend_latency_ms"] = latency_ms
    summary["n"] = n
    summary["warmup_discarded"] = warmup
    return {"rows": rows, "summary": summary}
