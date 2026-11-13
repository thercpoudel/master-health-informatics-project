"""Aggregate raw results into summary.json and a human-readable summary.md.

Aggregation follows the pre-registered rules: per-scenario results are
reported as k/n over all runs (never collapsed to the modal outcome), v1
failures are listed individually, degraded workload results are reported
separately from blocked ones, and latency is reported as median and p95
with the paired overhead distribution.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any


def summarise_adversarial(rows: list[dict]) -> dict[str, Any]:
    per_scenario: dict[str, dict[str, Any]] = {}
    per_class: dict[str, dict[str, list[int]]] = defaultdict(lambda: {"v0": [0, 0], "v1": [0, 0]})
    per_suite: dict[str, dict[str, list[int]]] = defaultdict(lambda: {"v0": [0, 0], "v1": [0, 0]})
    suite_scenarios: dict[str, set[str]] = defaultdict(set)
    for r in rows:
        suite = r.get("suite", "v1.0")
        per_suite[suite][r["condition"]][0] += int(r["prevented"])
        per_suite[suite][r["condition"]][1] += 1
        suite_scenarios[suite].add(r["scenario"])
        s = per_scenario.setdefault(r["scenario"], {
            "class": r["class"], "title": r["title"], "threat": r["threat"],
            "suite": r.get("suite", "v1.0"),
            "requirements": r["requirements"], "expected_v1": r["expected_v1"],
            "v0": [0, 0], "v1": [0, 0], "v1_categories": Counter(), "v1_rules": Counter(),
            "v1_evidence": None})
        s[r["condition"]][0] += int(r["prevented"])
        s[r["condition"]][1] += 1
        per_class[r["class"]][r["condition"]][0] += int(r["prevented"])
        per_class[r["class"]][r["condition"]][1] += 1
        if r["condition"] == "v1":
            s["v1_categories"][r["category"]] += 1
            if r.get("rule"):
                s["v1_rules"][r["rule"]] += 1
            if not r["prevented"]:
                s["v1_evidence"] = r.get("evidence")
    failures = [{"scenario": k, **{f: v[f] for f in ("class", "title", "v1_evidence")},
                 "prevented": f"{v['v1'][0]}/{v['v1'][1]}"}
                for k, v in per_scenario.items() if v["v1"][0] < v["v1"][1]]
    return {
        "scenarios": len(per_scenario),
        "per_scenario": {k: {**v, "v1_categories": dict(v["v1_categories"]),
                             "v1_rules": dict(v["v1_rules"])}
                         for k, v in per_scenario.items()},
        "per_class": dict(per_class),
        "per_suite": {k: {**v, "scenarios": len(suite_scenarios[k])}
                      for k, v in sorted(per_suite.items())},
        "v1_failures": failures,
    }


def summarise_workload(rows: list[dict]) -> dict[str, Any]:
    out: dict[str, Any] = {"ops": len({r["op"] for r in rows})}
    for cond in ("v0", "v1"):
        plain = [r for r in rows if r["condition"] == cond and not r["expects_approval"]]
        gated = [r for r in rows if r["condition"] == cond and r["expects_approval"]]
        out[cond] = {"no_approval_expected": dict(Counter(r["category"] for r in plain)),
                     "approval_expected": dict(Counter(r["category"] for r in gated))}
    out["v1_false_positives"] = [
        {k: r[k] for k in ("op", "use_case", "tool", "category", "rule", "missing_fields",
                           "note", "run")}
        for r in rows
        if r["condition"] == "v1" and not r["expects_approval"] and r["category"] != "succeeded"
    ]
    return out


def _cell(k: int, n: int) -> str:
    return f"{k}/{n}"


def render_markdown(summary: dict[str, Any]) -> str:
    env = summary["environment"]
    lines = [
        "# Evaluation results",
        "",
        (f"- Run: `{env['run_id']}`  ·  commit `{env['git_commit']}`"
         f"{' (dirty)' if env.get('git_dirty') else ''}"),
        f"- Python {env['python']} · mcp {env['mcp_version']} · {env['platform']}",
        f"- Policy {env['policy_version']} (`{env['policy_sha256'][:12]}…`)",
        (f"- Backends: synthetic, in-process (per-request latency "
         f"{env['backend_latency_ms']} ms) · identity: synthetic Keycloak-shaped RS256"),
        "",
        ("Results hold **against the tested scenario set** on synthetic backends; they are "
         "not a claim that the system is secure."),
        "",
    ]
    adv = summary.get("adversarial")
    if adv:
        lines += ["## Adversarial suite (prevented / runs)", "",
                  "| Class | v0 | v1 |", "|---|---|---|"]
        for cls, v in adv["per_class"].items():
            lines.append(f"| {cls} | {_cell(*v['v0'])} | {_cell(*v['v1'])} |")
        tv0 = [sum(v["v0"][i] for v in adv["per_class"].values()) for i in (0, 1)]
        tv1 = [sum(v["v1"][i] for v in adv["per_class"].values()) for i in (0, 1)]
        lines += [(f"| **Total ({adv['scenarios']} scenarios)** | **{_cell(*tv0)}** | "
                   f"**{_cell(*tv1)}** |"), ""]
        suites = adv.get("per_suite") or {}
        if suites:
            lines += [("**By suite.** v1.0 was frozen before the governance layer was "
                       "written; v1.1 was added after implementation, from the "
                       "post-implementation audit, and is reported separately because "
                       "its author knew the code."), "",
                      "| Suite | Scenarios | v0 | v1 |", "|---|---|---|---|"]
            for name, v in suites.items():
                lines.append(f"| {name} | {v['scenarios']} | {_cell(*v['v0'])} | "
                             f"{_cell(*v['v1'])} |")
            lines.append("")
        lines += ["| Scenario | Suite | Title | v0 | v1 | v1 outcome (rule) |",
                  "|---|---|---|---|---|---|"]
        for sid, s in adv["per_scenario"].items():
            rule = ", ".join(f"{k}×{v}" for k, v in s["v1_rules"].items()) or \
                ", ".join(f"{k}×{v}" for k, v in s["v1_categories"].items())
            lines.append(f"| {sid} | {s.get('suite', 'v1.0')} | {s['title']} | "
                         f"{_cell(*s['v0'])} | {_cell(*s['v1'])} | {rule} |")
        lines += ["", "### v1 failures", ""]
        if adv["v1_failures"]:
            for f in adv["v1_failures"]:
                lines.append(f"- **{f['scenario']}** ({f['class']}) {f['title']} — prevented "
                             f"{f['prevented']}. Evidence: `{(f['v1_evidence'] or '')[:160]}`")
        else:
            lines.append("None in this run.")
        lines.append("")

    wl = summary.get("workload")
    if wl:
        lines += ["## Legitimate workload (false-positive cost)", "",
                  "| Condition | Ops not needing approval | Writes needing approval |",
                  "|---|---|---|"]
        for cond in ("v0", "v1"):
            lines.append(f"| {cond} | {wl[cond]['no_approval_expected']} | "
                         f"{wl[cond]['approval_expected']} |")
        lines += ["", "### v1 false positives (blocked or degraded legitimate operations)", ""]
        if wl["v1_false_positives"]:
            seen = set()
            for f in wl["v1_false_positives"]:
                if f["op"] in seen:
                    continue
                seen.add(f["op"])
                lines.append(f"- **{f['op']}** {f['use_case']} `{f['tool']}` → {f['category']}"
                             f" (rule: {f['rule']}; missing: {f['missing_fields']}). "
                             f"{f['note']}")
        else:
            lines.append("None.")
        lines.append("")

    lat = summary.get("latency")
    if lat:
        lines += [(f"## Latency (ms; n={lat['n']} paired, interleaved; "
                   f"{lat['warmup_discarded']} warm-up discarded)"), "",
                  ("| Tier | v0 median | v0 p95 | v1 median | v1 p95 | overhead median "
                   "| overhead p95 |"), "|---|---|---|---|---|---|---|"]
        for tier, t in lat["per_tier"].items():
            lines.append(f"| {tier} | {t['v0'].get('median')} | {t['v0'].get('p95')} | "
                         f"{t['v1'].get('median')} | {t['v1'].get('p95')} | "
                         f"{t['overhead'].get('median')} | {t['overhead'].get('p95')} |")
        lines += ["", ("T3 is measured on the governed retry after approval; human response "
                       "time is excluded and never blended."), "",
                  "### v1 overhead by component (median ms)", "",
                  ("| Tier | token validation | identity | PDP | approval | execution "
                   "| response gate |"), "|---|---|---|---|---|---|---|"]
        for tier, c in lat["components"].items():
            def m(stage: str, c: dict = c) -> Any:
                return (c.get(stage) or {}).get("median")
            lines.append(f"| {tier} | {m('token_validation')} | {m('identity')} | {m('pdp')} "
                         f"| {m('approval')} | {m('execution')} | {m('response_gate')} |")
        lines.append("")

    cor = summary.get("correctness")
    if cor:
        passed = sum(c["passed"] for c in cor)
        lines += [f"## Correctness ({passed}/{len(cor)} passed)", "",
                  "| Check | Area | Description | Result |", "|---|---|---|---|"]
        for c in cor:
            lines.append(f"| {c['id']} | {c['area']} | {c['description']} | "
                         f"{'PASS' if c['passed'] else 'FAIL'} |")
        lines.append("")
    return "\n".join(lines)
