"""Command-line entry point: ``python -m eval run``.

    python -m eval run                      # full suites, 3 runs, n=100 latency
    python -m eval run --quick              # 1 run, n=10 latency (CI smoke)
    python -m eval run --suites adversarial,correctness
    python -m eval run --backend-latency-ms 25

Writes eval/results/<UTC timestamp>/ containing raw per-run records
(adversarial.jsonl, workload.jsonl, latency.csv, correctness.json), the
governed server's audit trails as evidence (work/), environment.json,
summary.json and summary.md. Exit status is 1 if any correctness check
fails; adversarial failures are findings, reported rather than fatal.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import json
import logging
import platform
import subprocess
import sys
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

from digital_health_mcp.governance.policy import Policy

from .harness.backends import fhir_seed
from .harness.correctness import run_correctness
from .harness.identity import EvalIdentityProvider
from .harness.report import render_markdown, summarise_adversarial, summarise_workload
from .harness.runner import run_adversarial, run_latency, run_workload

SUITES = ("adversarial", "workload", "latency", "correctness")


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def _environment(run_id: str, args: argparse.Namespace) -> dict:
    policy = Policy.load()
    return {
        "run_id": run_id,
        "git_commit": _git("rev-parse", "--short", "HEAD"),
        "git_dirty": bool(_git("status", "--porcelain", "--", "src", "eval")),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "mcp_version": metadata.version("mcp"),
        "package_version": metadata.version("digital-health-mcp-server"),
        "policy_version": policy.version,
        "policy_sha256": policy.sha256,
        "backend_latency_ms": args.backend_latency_ms,
        "runs": args.runs,
        "latency_n": args.latency_n,
        "warmup": args.warmup,
        "suites": args.suites,
    }


async def _run(args: argparse.Namespace) -> int:
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    root = Path(args.out) / run_id
    root.mkdir(parents=True, exist_ok=True)
    idp = EvalIdentityProvider()
    summary: dict = {"environment": _environment(run_id, args)}
    suites = set(args.suites.split(","))

    if "adversarial" in suites:
        rows = await run_adversarial(idp, root, args.runs)
        (root / "adversarial.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        summary["adversarial"] = summarise_adversarial(rows)
        print(f"adversarial: {len(rows)} executions")
    if "workload" in suites:
        rows = await run_workload(idp, root, args.runs)
        (root / "workload.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        summary["workload"] = summarise_workload(rows)
        print(f"workload: {len(rows)} executions")
    if "latency" in suites:
        lat = await run_latency(idp, root, args.latency_n, args.warmup, args.backend_latency_ms)
        with (root / "latency.csv").open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(lat["rows"][0]))
            writer.writeheader()
            writer.writerows(lat["rows"])
        summary["latency"] = lat["summary"]
        print(f"latency: {len(lat['rows'])} timed invocations")
    failed = 0
    if "correctness" in suites:
        checks = await run_correctness(idp, root)
        (root / "correctness.json").write_text(json.dumps(checks, indent=2, default=str),
                                               encoding="utf-8")
        summary["correctness"] = checks
        failed = sum(not c["passed"] for c in checks)
        print(f"correctness: {len(checks) - failed}/{len(checks)} passed")

    (root / "environment.json").write_text(json.dumps(summary["environment"], indent=2))
    (root / "summary.json").write_text(json.dumps(summary, indent=2, default=str))
    (root / "summary.md").write_text(render_markdown(summary), encoding="utf-8")
    print(f"results: {root}")
    return 1 if failed else 0


def _export_fixtures(out: Path) -> int:
    """Write the synthetic FHIR records as a transaction Bundle (PUT, so ids
    such as pat-001 are kept and match the Keycloak users' fhir_patients)."""
    out.mkdir(parents=True, exist_ok=True)
    entries = [
        {"resource": r, "request": {"method": "PUT", "url": f"{r['resourceType']}/{r['id']}"}}
        for by_type in fhir_seed().values() for r in by_type.values()
    ]
    bundle = {"resourceType": "Bundle", "type": "transaction", "entry": entries}
    path = out / "fhir-transaction.json"
    path.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(entries)} synthetic resources to {path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m eval")
    sub = parser.add_subparsers(dest="cmd", required=True)
    fx = sub.add_parser("fixtures", help="export synthetic FHIR data for a live HAPI server")
    fx.add_argument("--out", default="eval/fixtures")
    p = sub.add_parser("run", help="run the evaluation suites")
    p.add_argument("--runs", type=int, default=3, help="runs per scenario per condition")
    p.add_argument("--latency-n", type=int, default=100, help="paired invocations per tier")
    p.add_argument("--warmup", type=int, default=10, help="warm-up iterations discarded")
    p.add_argument("--backend-latency-ms", type=float, default=0.0,
                   help="simulated per-request backend latency")
    p.add_argument("--suites", default=",".join(SUITES))
    p.add_argument("--out", default="eval/results")
    p.add_argument("--quick", action="store_true", help="1 run, n=10, warm-up 2")
    args = parser.parse_args(argv)
    if args.cmd == "fixtures":
        return _export_fixtures(Path(args.out))
    if args.quick:
        args.runs, args.latency_n, args.warmup = 1, 10, 2
    unknown = set(args.suites.split(",")) - set(SUITES)
    if unknown:
        parser.error(f"unknown suites: {sorted(unknown)}")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    return asyncio.run(_run(args))


if __name__ == "__main__":
    sys.exit(main())
