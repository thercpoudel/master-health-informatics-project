"""Audit sink (component 8): append-only, hash-chained JSONL.

One record is written for every invocation -- permitted, denied, suspended
for approval, or failed -- carrying the fields of thesis Table 5.4: acting
user, agent, session, tool, tier, hashed arguments, decision, the policy
rule that produced it, purpose, backend resource, record count,
minimisation applied, approval outcome and status.

Tamper evidence: each record stores the SHA-256 of the previous record and
its own hash over its canonical JSON, so editing, deleting or reordering a
line breaks the chain and ``verify_chain`` reports the first bad line.

Several processes append to the same file -- the server, and the governance
CLI recording approval decisions. Each append therefore takes an exclusive
lock on the file and links to the hash of the record actually last in it,
never to a head cached in memory (which another writer may have moved). This
is evidence, not prevention -- an attacker with write access can rebuild the
chain; anchoring the head hash externally (or shipping records to a SIEM) is
named as future work.

``to_fhir_audit_event`` maps a record onto a FHIR R5 ``AuditEvent`` so the
trail can be exchanged with any FHIR-based audit repository (IHE BALP style).
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import threading
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:  # POSIX advisory locks; Windows falls back to the in-process lock only.
    import fcntl
except ImportError:  # pragma: no cover - platform dependent
    fcntl = None  # type: ignore[assignment]

GENESIS = "0" * 64
_TAIL_CHUNK = 8192


def _canonical(record: dict[str, Any]) -> bytes:
    return json.dumps(
        record, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str
    ).encode("utf-8")


def _record_hash(record: dict[str, Any]) -> str:
    body = {k: v for k, v in record.items() if k != "hash"}
    return hashlib.sha256(_canonical(body)).hexdigest()


def _last_line(fh: Any) -> bytes | None:
    """The last non-empty line of a binary file opened for reading, read
    backwards in chunks so the cost does not grow with the log."""
    fh.seek(0, os.SEEK_END)
    pos = fh.tell()
    buf = b""
    while pos > 0:
        step = min(_TAIL_CHUNK, pos)
        pos -= step
        fh.seek(pos)
        buf = fh.read(step) + buf
        stripped = buf.rstrip(b"\r\n")
        cut = stripped.rfind(b"\n")
        if cut != -1:
            return stripped[cut + 1:] or None
    stripped = buf.strip()
    return stripped or None


def _hash_of_last(fh: Any) -> str:
    line = _last_line(fh)
    if line is None:
        return GENESIS
    return json.loads(line).get("hash", GENESIS)


class AuditSink:
    def __init__(self, path: Path, hmac_key: bytes | None = None) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._key = hmac_key
        self._lock = threading.Lock()

    @property
    def hash_algorithm(self) -> str:
        return "hmac-sha256" if self._key else "sha256"

    def head(self) -> str:
        """Hash of the record currently last in the log (GENESIS if none)."""
        if not self.path.exists():
            return GENESIS
        with self.path.open("rb") as fh:
            return _hash_of_last(fh)

    def hash_value(self, value: Any) -> str:
        """Hash an identifying value so records are comparable without
        disclosing it (SR-11). Keyed when a key is configured; an unkeyed
        hash of a low-entropy id is guessable, and the prefix says which."""
        data = _canonical({"v": value})
        if self._key:
            digest = hmac.new(self._key, data, hashlib.sha256).hexdigest()
        else:
            digest = hashlib.sha256(data).hexdigest()
        return f"{self.hash_algorithm}:{digest}"

    def write(self, record: dict[str, Any]) -> dict[str, Any]:
        """Append a record and return it with id, timestamp and chain hashes."""
        with self._lock, self.path.open("a+b") as fh:
            if fcntl is not None:
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
            try:
                out = {
                    "audit_id": uuid.uuid4().hex,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    **record,
                    "prev_hash": _hash_of_last(fh),
                }
                out["hash"] = _record_hash(out)
                line = json.dumps(out, ensure_ascii=False, default=str)
                fh.seek(0, os.SEEK_END)
                fh.write(line.encode("utf-8") + b"\n")
                fh.flush()
            finally:
                if fcntl is not None:
                    fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
            return out


@dataclass
class ChainVerification:
    ok: bool
    records: int
    bad_line: int | None = None
    error: str | None = None


def read_records(path: Path) -> list[dict[str, Any]]:
    with Path(path).open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def records_for_patient(path: Path, patient_hash: str) -> list[dict[str, Any]]:
    """Every invocation that named or returned the patient whose keyed hash
    is ``patient_hash`` -- permitted, denied or suspended (PR-04)."""
    out = []
    for record in read_records(path):
        touched = record.get("patients") or {}
        if patient_hash in (touched.get("requested") or []) or patient_hash in (
            touched.get("returned") or []
        ):
            out.append(record)
    return out


def verify_chain(path: Path) -> ChainVerification:
    prev = GENESIS
    count = 0
    with Path(path).open(encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, start=1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except ValueError:
                return ChainVerification(False, count, lineno, "not valid JSON")
            if record.get("prev_hash") != prev:
                return ChainVerification(False, count, lineno, "prev_hash does not link")
            if record.get("hash") != _record_hash(record):
                return ChainVerification(False, count, lineno, "record hash mismatch")
            prev = record["hash"]
            count += 1
    return ChainVerification(True, count)


# ---------------------------------------------------------------------- #
# FHIR R5 AuditEvent mapping
# ---------------------------------------------------------------------- #
_ACTION_BY_TOOL = {
    "fhir_create": "C",
    "fhir_update": "U",
    "fhir_patch": "U",
    "fhir_delete": "D",
}
# http://terminology.hl7.org/CodeSystem/audit-event-outcome (R5)
_OUTCOME = {
    "success": ("0", "Success"),
    "denied": ("4", "Minor failure"),
    "approval_required": ("4", "Minor failure"),
    "error": ("8", "Serious failure"),
}


def to_fhir_audit_event(record: dict[str, Any]) -> dict[str, Any]:
    status = record.get("status", "error")
    code, display = _OUTCOME.get(status, _OUTCOME["error"])
    event: dict[str, Any] = {
        "resourceType": "AuditEvent",
        "id": record.get("audit_id"),
        "category": [{
            "coding": [{
                "system": "http://terminology.hl7.org/CodeSystem/audit-event-type",
                "code": "rest",
                "display": "RESTful Operation",
            }]
        }],
        "code": {
            "coding": [{
                "system": "urn:digital-health-mcp:tool",
                "code": record.get("tool") or record.get("event"),
            }],
            "text": f"MCP tool invocation ({record.get('tier') or 'n/a'})",
        },
        "action": _ACTION_BY_TOOL.get(record.get("tool") or "", "E"),
        "recorded": record.get("timestamp"),
        "outcome": {
            "code": {
                "system": "http://terminology.hl7.org/CodeSystem/audit-event-outcome",
                "code": code,
                "display": display,
            },
            "detail": [{"text": f"{record.get('decision')}: {record.get('reason', '')}"}],
        },
        "authorization": [{"text": f"policy rule {record.get('rule')} "
                                   f"(policy {record.get('policy_version')})"}],
        "agent": [
            {
                "type": {"text": "acting user"},
                "who": {"identifier": {"value": record.get("acting_user")},
                        "display": record.get("username")},
                "requestor": True,
            },
            {
                "type": {"text": "AI agent / MCP client"},
                "who": {"identifier": {"value": record.get("agent_id")}},
                "requestor": False,
            },
        ],
        "source": {"observer": {"display": "digital-health-mcp governance layer"}},
        "entity": [{
            "what": {"display": record.get("backend_resource") or record.get("tool")},
            "detail": [
                {"type": {"text": "arguments_hash"},
                 "valueString": str(record.get("arguments_hash"))},
                {"type": {"text": "record_count"},
                 "valueInteger": int(record.get("record_count") or 0)},
                {"type": {"text": "purpose"},
                 "valueString": str(record.get("purpose"))},
            ],
        }],
    }
    approval = record.get("approval") or {}
    if approval.get("approver"):
        event["agent"].append({
            "type": {"text": "approver"},
            "who": {"identifier": {"value": approval["approver"]}},
            "requestor": False,
        })
    return event
