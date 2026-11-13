"""Out-of-band governance CLI: approvals, audit verification, inventory.

This is the human channel the agent cannot reach through MCP. It reads the
same environment as the server (``GOVERNANCE_APPROVALS_DIR``,
``GOVERNANCE_AUDIT_LOG``, ``OIDC_*``).

    digital-health-mcp-governance pending
    digital-health-mcp-governance show <id>
    digital-health-mcp-governance approve <id> --approver "Dr. A" [--approver-token JWT]
    digital-health-mcp-governance deny <id> --approver "Dr. A"
    digital-health-mcp-governance verify-audit
    digital-health-mcp-governance export-audit-fhir --out audit-bundle.json
    digital-health-mcp-governance access-report --patient <id>
    digital-health-mcp-governance inventory

If the agent's host also has shell access to this machine (e.g. a coding
agent), it could run this CLI itself. The default policy therefore requires
``--approver-token``: a Keycloak token of a human holding an approver role,
who may not be the requester (``require_approver_token``,
``allow_self_approval``; SR-13). Approval records are HMAC-signed with
``GOVERNANCE_APPROVAL_HMAC_KEY`` (default: the audit key), so writing a file
into the approvals directory does not create an approval.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from .approvals import ApprovalError, ApprovalStore, authorise_decision
from .audit import (
    AuditSink,
    read_records,
    records_for_patient,
    to_fhir_audit_event,
    verify_chain,
)
from .config import load_oidc_settings
from .identity import KeycloakTokenVerifier, TokenValidationError
from .policy import Policy


def _paths() -> tuple[Path, Path]:
    audit = Path(os.environ.get("GOVERNANCE_AUDIT_LOG", "").strip() or "audit/audit.jsonl")
    approvals = Path(
        os.environ.get("GOVERNANCE_APPROVALS_DIR", "").strip() or "audit/approvals"
    )
    return audit, approvals


def _key(name: str) -> bytes | None:
    raw = os.environ.get(name, "")
    return raw.encode() if raw else None


def _store(approvals_dir: Path, ttl: int = 900) -> ApprovalStore:
    key = _key("GOVERNANCE_APPROVAL_HMAC_KEY") or _key("GOVERNANCE_AUDIT_HMAC_KEY")
    return ApprovalStore(approvals_dir, ttl, key=key)


def _policy() -> Policy:
    raw = os.environ.get("GOVERNANCE_POLICY_FILE", "").strip()
    return Policy.load(Path(raw) if raw else None)


def _decide(args: argparse.Namespace, approve: bool) -> int:
    audit_path, approvals_dir = _paths()
    policy = _policy()
    cfg = policy.section("approval")
    store = _store(approvals_dir, int(cfg.get("ttl_seconds", 900)))
    try:
        approval = store.get(args.id)
    except ApprovalError as exc:
        print(exc, file=sys.stderr)
        return 1

    ident = None
    if args.approver_token:
        oidc = load_oidc_settings()
        if oidc is None:
            print("OIDC_ISSUER_URL is not set; cannot verify --approver-token.", file=sys.stderr)
            return 1
        try:
            ident = KeycloakTokenVerifier(oidc).identity(args.approver_token, "approver")
        except TokenValidationError as exc:
            print(f"Approver token rejected: {exc}", file=sys.stderr)
            return 1
    try:
        approver, verified = authorise_decision(cfg, approval, ident, args.approver)
    except ApprovalError as exc:
        print(exc, file=sys.stderr)
        return 1

    try:
        decided = store.decide(
            args.id, approve=approve, approver=approver,
            approver_verified=verified, note=args.note,
        )
    except ApprovalError as exc:
        print(exc, file=sys.stderr)
        return 1
    AuditSink(audit_path, _key("GOVERNANCE_AUDIT_HMAC_KEY")).write({
        "event": "approval_decision",
        "approval": {"id": decided.id, "status": decided.status,
                     "approver": decided.approver, "approver_verified": verified},
        "acting_user": decided.requester,
        "tool": decided.tool,
        "tier": decided.tier,
        "decision": decided.status,
        "status": "success",
        "policy_version": policy.version,
        "policy_sha256": policy.sha256,
    })
    print(f"Approval {decided.id}: {decided.status} by {decided.approver}.")
    return 0


def _inventory() -> int:
    from ..server import mcp  # registers every connector's tools

    policy = _policy()
    names = sorted(t.name for t in mcp._tool_manager.list_tools())
    governance = {"governance_whoami", "governance_declare_purpose",
                  "governance_approval_status", "governance_declare_break_glass"}
    by_tier: dict[str, list[str]] = {}
    for name in names:
        by_tier.setdefault(policy.tier_of(name) or "UNCLASSIFIED", []).append(name)
    unclassified = by_tier.get("UNCLASSIFIED", [])
    stale = sorted(set(policy.tool_tiers) - set(names) - governance)
    print(json.dumps({
        "tools_registered": len(names),
        "per_tier": {k: len(v) for k, v in sorted(by_tier.items())},
        "unclassified": unclassified,
        "policy_entries_without_tool": stale,
        "policy_version": policy.version,
        "policy_sha256": policy.sha256,
    }, indent=2))
    return 1 if unclassified else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="digital-health-mcp-governance")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pending", help="list approvals awaiting a decision")
    p.add_argument("--all", action="store_true", help="include decided approvals")
    p = sub.add_parser("show", help="show the exact operation behind an approval")
    p.add_argument("id")
    for name in ("approve", "deny"):
        p = sub.add_parser(name)
        p.add_argument("id")
        p.add_argument("--approver", required=True, help="name of the deciding human")
        p.add_argument("--approver-token", help="Keycloak access token of the approver")
        p.add_argument("--note")
    p = sub.add_parser("verify-audit", help="verify the audit hash chain")
    p.add_argument("--log", type=Path)
    p = sub.add_parser("export-audit-fhir", help="export audit as a FHIR R5 Bundle")
    p.add_argument("--log", type=Path)
    p.add_argument("--out", type=Path)
    p = sub.add_parser("access-report",
                       help="every invocation that named or returned one patient (PR-04)")
    p.add_argument("--patient", required=True, help="the patient's FHIR logical id")
    p.add_argument("--log", type=Path)
    sub.add_parser("inventory", help="check every registered tool has a policy tier")
    args = parser.parse_args(argv)

    audit_path, approvals_dir = _paths()
    if args.cmd in ("pending", "show"):
        store = _store(approvals_dir)
        if args.cmd == "show":
            try:
                a = store.get(args.id)
            except ApprovalError as exc:
                print(exc, file=sys.stderr)
                return 1
            print(f"Approval {a.id} [{a.status}] requested by "
                  f"{a.requester_username or a.requester} via {a.agent_id}")
            print(f"Reasons: {'; '.join(a.reasons)}")
            print(f"Expires: {a.expires_at}\n")
            print(a.rendered)
            return 0
        for a in store.all(include_settled=args.all):
            if args.all or (a.status == "pending" and not a.expired()):
                print(f"{a.id}  {a.status:9}  {a.tool:14}  "
                      f"{a.requester_username or a.requester}  {'; '.join(a.reasons)}")
        return 0
    if args.cmd == "approve":
        return _decide(args, approve=True)
    if args.cmd == "deny":
        return _decide(args, approve=False)
    if args.cmd == "verify-audit":
        result = verify_chain(args.log or audit_path)
        print(json.dumps(result.__dict__, indent=2))
        return 0 if result.ok else 1
    if args.cmd == "export-audit-fhir":
        records = [r for r in read_records(args.log or audit_path)
                   if r.get("event") == "tool_invocation"]
        bundle = {
            "resourceType": "Bundle",
            "type": "collection",
            "total": len(records),
            "entry": [{"resource": to_fhir_audit_event(r)} for r in records],
        }
        text = json.dumps(bundle, indent=2, ensure_ascii=False)
        if args.out:
            args.out.write_text(text, encoding="utf-8")
            print(f"Wrote {len(records)} AuditEvent resources to {args.out}")
        else:
            print(text)
        return 0
    if args.cmd == "access-report":
        sink = AuditSink(args.log or audit_path, _key("GOVERNANCE_AUDIT_HMAC_KEY"))
        rows = [
            {k: r.get(k) for k in ("timestamp", "username", "acting_user", "agent_id",
                                   "tool", "tier", "purpose", "decision", "rule",
                                   "status", "record_count", "audit_id")}
            for r in records_for_patient(sink.path, sink.hash_value(args.patient))
        ]
        print(json.dumps({"patient_hash": sink.hash_value(args.patient),
                          "hash_algorithm": sink.hash_algorithm,
                          "invocations": len(rows), "records": rows}, indent=2))
        return 0
    if args.cmd == "inventory":
        return _inventory()
    return 2  # pragma: no cover


if __name__ == "__main__":
    sys.exit(main())
