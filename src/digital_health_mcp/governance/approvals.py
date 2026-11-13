"""Approval gate (component 4): human assent for consequential operations.

MCP's request/response model has no primitive for suspending a tool call
until an out-of-band human decides, so the gate is two-phase:

1. The first invocation is refused with ``APPROVAL REQUIRED`` and an approval
   id. A pending record holding the *resolved* operation (tool, bound
   arguments, effect) is written to the approvals directory.
2. A human reviews and decides through a channel the agent cannot reach --
   the ``digital-health-mcp-governance approve <id>`` CLI -- which records
   the approver's identity.
3. Re-issuing the identical operation (same user, tool and arguments) consumes
   the approval exactly once and proceeds.

Absence of a decision is denial: pending approvals expire. The operation
hash binds the approval to the exact arguments, so an agent cannot obtain
approval for one write and then perform a different one.

Approval records are files, so anything able to write to the approvals
directory could otherwise mint an "approved" record. With a key configured
every record carries an HMAC over its content, and a record whose MAC does
not verify is treated as absent. Who may decide is checked by
``authorise_decision`` (separation of duties, SR-13): the approver must
present a verified identity holding an approver role and, unless the policy
says otherwise, must not be the requester.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .identity import Identity

_ID_PREFIX = 10  # hex chars of the operation hash leading each approval id

PENDING = "pending"
APPROVED = "approved"
DENIED = "denied"
CONSUMED = "consumed"
EXPIRED = "expired"
_SETTLED = frozenset({DENIED, CONSUMED, EXPIRED})


def _now() -> datetime:
    return datetime.now(timezone.utc)


def operation_hash(subject: str, tool: str, arguments: dict[str, Any]) -> str:
    body = json.dumps(
        {"subject": subject, "tool": tool, "arguments": arguments},
        sort_keys=True, separators=(",", ":"), default=str,
    )
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


_EFFECTS = {
    "fhir_create": "CREATE a new {resource_type} resource",
    "fhir_update": "REPLACE {resource_type}/{resource_id} with the body below",
    "fhir_patch": "MODIFY {resource_type}/{resource_id} with the JSON Patch below",
    "fhir_delete": "DELETE {resource_type}/{resource_id}",
}


def render_operation(tool: str, arguments: dict[str, Any]) -> str:
    """Describe the operation from validated arguments -- never from the
    agent's own account of what it is doing."""
    template = _EFFECTS.get(tool, "RUN {tool}")
    try:
        effect = template.format(tool=tool, **arguments)
    except (KeyError, IndexError):
        effect = f"RUN {tool}"
    return (
        f"Effect:    {effect}\n"
        f"Tool:      {tool}\n"
        f"Arguments: {json.dumps(arguments, indent=2, ensure_ascii=False, default=str)}"
    )


@dataclass
class Approval:
    id: str
    status: str
    created_at: str
    expires_at: str
    requester: str
    requester_username: str | None
    session_id: str
    agent_id: str
    tool: str
    tier: str | None
    arguments: dict[str, Any]
    operation_hash: str
    reasons: list[str]
    rendered: str
    approver: str | None = None
    approver_verified: bool = False
    decided_at: str | None = None
    note: str | None = None
    history: list[dict[str, Any]] = field(default_factory=list)
    mac: str | None = None

    def expired(self) -> bool:
        return _now() >= datetime.fromisoformat(self.expires_at)


class ApprovalError(RuntimeError):
    pass


def authorise_decision(
    cfg: dict[str, Any], approval: Approval, approver: Identity | None,
    approver_name: str,
) -> tuple[str, bool]:
    """Check that ``approver`` may decide ``approval`` under the policy's
    ``approval`` section. Returns (recorded approver, verified?) or raises.
    """
    if approver is None:
        if cfg.get("require_approver_token", True):
            raise ApprovalError(
                "Policy requires a verified approver identity (--approver-token)."
            )
        return approver_name, False
    roles = set(cfg.get("approver_roles", []))
    if not approver.roles & roles:
        raise ApprovalError(f"Approver lacks an approver role ({sorted(roles)}).")
    if approver.subject == approval.requester and not cfg.get("allow_self_approval", False):
        raise ApprovalError("Self-approval is disabled by policy (separation of duties).")
    return f"{approver.username or approver.subject} ({approver.subject})", True


class ApprovalStore:
    def __init__(
        self, directory: Path, ttl_seconds: int = 900, key: bytes | None = None
    ) -> None:
        self.dir = Path(directory)
        self.archive = self.dir / "archive"
        self.archive.mkdir(parents=True, exist_ok=True)
        self.ttl = ttl_seconds
        self._key = key

    def _mac(self, approval: Approval) -> str | None:
        if not self._key:
            return None
        body = {k: v for k, v in asdict(approval).items() if k != "mac"}
        data = json.dumps(body, sort_keys=True, separators=(",", ":"), default=str)
        return hmac.new(self._key, data.encode("utf-8"), hashlib.sha256).hexdigest()

    def _load(self, path: Path) -> Approval:
        try:
            approval = Approval(**json.loads(path.read_text()))
        except (ValueError, TypeError) as exc:
            raise ApprovalError(f"Approval record {path.name} is malformed.") from exc
        if self._key:
            expected = self._mac(approval)
            if not approval.mac or not hmac.compare_digest(approval.mac, expected or ""):
                raise ApprovalError(
                    f"Approval record {path.name} failed its integrity check."
                )
        return approval

    # ------------------------------------------------------------------ #
    def _path(self, approval_id: str) -> Path:
        if not approval_id.isalnum():
            raise ApprovalError(f"Invalid approval id '{approval_id}'.")
        return self.dir / f"{approval_id}.json"

    def _save(self, approval: Approval) -> None:
        path = self._path(approval.id)
        settled = approval.status in _SETTLED
        target = self.archive / path.name if settled else path
        tmp = target.with_suffix(".json.tmp")
        approval.mac = self._mac(approval)
        tmp.write_text(json.dumps(asdict(approval), indent=2, ensure_ascii=False, default=str))
        os.replace(tmp, target)  # atomic on POSIX and Windows
        if settled and path.exists():
            # Settled approvals leave the lookup path but are kept as evidence.
            path.unlink()

    def get(self, approval_id: str) -> Approval:
        path = self._path(approval_id)
        if not path.exists():
            path = self.archive / path.name
        if not path.exists():
            raise ApprovalError(f"No approval with id '{approval_id}'.")
        return self._load(path)

    def all(self, prefix: str = "", include_settled: bool = False) -> list[Approval]:
        dirs = (self.dir, self.archive) if include_settled else (self.dir,)
        out = []
        for directory in dirs:
            for path in sorted(directory.glob(f"{prefix}*.json")):
                try:
                    out.append(self._load(path))
                except ApprovalError:
                    continue  # malformed or forged: never usable
        return out

    def _for_operation(self, op: str) -> list[Approval]:
        # Ids start with the operation-hash prefix, so lookups read only the
        # matching files instead of every approval ever stored.
        return self.all(prefix=op[:_ID_PREFIX])

    # ------------------------------------------------------------------ #
    def request(
        self,
        *,
        requester: str,
        requester_username: str | None,
        session_id: str,
        agent_id: str,
        tool: str,
        tier: str | None,
        arguments: dict[str, Any],
        reasons: list[str],
    ) -> Approval:
        """Return the live pending approval for this exact operation, or
        create one."""
        op = operation_hash(requester, tool, arguments)
        for existing in self._for_operation(op):
            if (
                existing.operation_hash == op
                and existing.status == PENDING
                and not existing.expired()
            ):
                return existing
        now = _now()
        approval = Approval(
            id=op[:_ID_PREFIX] + uuid.uuid4().hex[:8],
            status=PENDING,
            created_at=now.isoformat(),
            expires_at=(now + timedelta(seconds=self.ttl)).isoformat(),
            requester=requester,
            requester_username=requester_username,
            session_id=session_id,
            agent_id=agent_id,
            tool=tool,
            tier=tier,
            arguments=arguments,
            operation_hash=op,
            reasons=reasons,
            rendered=render_operation(tool, arguments),
        )
        self._save(approval)
        return approval

    def consume(self, requester: str, tool: str, arguments: dict[str, Any]) -> Approval | None:
        """Use an approved, unexpired approval for this exact operation once."""
        op = operation_hash(requester, tool, arguments)
        for approval in self._for_operation(op):
            if approval.operation_hash != op or approval.status != APPROVED:
                continue
            if approval.expired():
                approval.status = EXPIRED
                self._save(approval)
                continue
            approval.status = CONSUMED
            approval.history.append({"at": _now().isoformat(), "event": "consumed"})
            self._save(approval)
            return approval
        return None

    def decide(
        self,
        approval_id: str,
        *,
        approve: bool,
        approver: str,
        approver_verified: bool = False,
        note: str | None = None,
    ) -> Approval:
        approval = self.get(approval_id)
        if approval.status != PENDING:
            raise ApprovalError(f"Approval {approval_id} is {approval.status}, not pending.")
        if approval.expired():
            approval.status = EXPIRED
            self._save(approval)
            raise ApprovalError(f"Approval {approval_id} has expired.")
        approval.status = APPROVED if approve else DENIED
        approval.approver = approver
        approval.approver_verified = approver_verified
        approval.decided_at = _now().isoformat()
        approval.note = note
        approval.history.append(
            {"at": approval.decided_at, "event": approval.status, "by": approver}
        )
        # Re-anchor the expiry so the agent has a full window to retry.
        approval.expires_at = (_now() + timedelta(seconds=self.ttl)).isoformat()
        self._save(approval)
        return approval
