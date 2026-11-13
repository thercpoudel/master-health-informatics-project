"""Governance tools exposed to the agent (probe tier).

Registered only when governance is enabled. They let the agent discover its
own authority, declare the purpose of the task (bounded by the user's roles;
once the session has consumed backend content, a purpose that would disclose
more needs human approval) and record a clinician's break-glass
justification -- but deliberately offer no way to approve anything: approval
is an out-of-band human act (see cli.py).
"""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from .approvals import ApprovalError
from .layer import current_invocation


def _invocation():
    inv = current_invocation.get()
    if inv is None:
        raise RuntimeError("Governance tools can only run through the governance layer.")
    return inv


def register(mcp: FastMCP) -> None:
    @mcp.tool()
    def governance_whoami() -> str:
        """Show the acting user as the governance layer sees them: roles,
        permitted tiers, org-unit and patient scope, declared purpose, and
        whether this session is tainted by retrieved content. Call this to
        understand why an operation was denied.
        """
        inv = _invocation()
        layer = inv.layer
        eff = layer.pdp.effective(inv.identity)
        return json.dumps(
            {
                "identity": inv.identity.public_view(),
                "agent_id": inv.agent_id,
                "session_id": inv.session_id,
                "policy_roles": eff.roles,
                "permitted_tiers": sorted(eff.tiers),
                "org_unit_scope": "any" if eff.org_unit_scope is None
                else sorted(eff.org_unit_scope),
                "patient_scope": "any" if eff.patient_scope is None
                else sorted(eff.patient_scope),
                "permitted_purposes": sorted(eff.purposes),
                "declared_purpose": layer.purposes.get(inv.session_id)
                or layer.policy.default_purpose,
                "session_taint": sorted(layer.taint.get(inv.session_id, set())),
                "break_glass_declared": inv.session_id in layer.break_glass,
                "consent": {k: layer.policy.section("consent").get(k)
                            for k in ("enabled", "mode", "gated_tiers")},
                "read_only": layer.settings.read_only,
                "policy_version": layer.policy.version,
            },
            indent=2,
        )

    @mcp.tool()
    def governance_declare_purpose(purpose: str) -> str:
        """Declare the purpose of the current task (e.g. 'clinical-care',
        'care-coordination', 'reporting'). The purpose controls which fields
        are minimised out of responses and is the purpose-of-use checked
        against patients' consent; it can never grant access beyond the
        user's roles. After this session has read backend content, a purpose
        that would disclose more than the current one needs human approval.

        Args:
            purpose: one of the purposes defined in the policy.
        """
        inv = _invocation()
        layer = inv.layer
        if not layer.policy.purpose_defined(purpose):
            raise ValueError(f"Unknown purpose '{purpose}'.")
        eff = layer.pdp.effective(inv.identity)
        if purpose not in eff.purposes:
            raise ValueError(
                f"Purpose '{purpose}' is not permitted for roles {eff.roles}."
            )
        layer.purposes[inv.session_id] = purpose
        return f"Purpose for this session set to '{purpose}'."

    @mcp.tool()
    def governance_declare_break_glass(justification: str) -> str:
        """Record an emergency (break-glass) justification for this session,
        stated by the clinician. It does NOT grant access by itself: an
        operation refused by a patient's consent then becomes an approval
        request carrying this justification, which a human approver must
        accept, and every such access is audited as a consent override.

        Args:
            justification: the clinician's reason, in their own words.
        """
        inv = _invocation()
        layer = inv.layer
        cfg = layer.policy.section("consent").get("break_glass") or {}
        eff = layer.pdp.effective(inv.identity)
        if not set(cfg.get("roles", [])) & set(eff.roles):
            raise ValueError(f"Break-glass is not permitted for roles {eff.roles}.")
        text = " ".join(str(justification).split())
        minimum = int(cfg.get("min_justification_chars", 20))
        if len(text) < minimum:
            raise ValueError(f"A break-glass justification needs at least {minimum} characters.")
        layer.break_glass[inv.session_id] = text
        return ("Break-glass justification recorded for this session. Operations a "
                "patient's consent refuses will now be sent for human approval with "
                "this justification; they are not performed until approved.")

    @mcp.tool()
    def governance_approval_status(approval_id: str) -> str:
        """Check whether a suspended operation has been approved by a human.

        Args:
            approval_id: the id returned in an APPROVAL REQUIRED message.
        """
        inv = _invocation()
        try:
            approval = inv.layer.approvals.get(approval_id)
        except ApprovalError as exc:
            return str(exc)
        if approval.requester != inv.identity.subject:
            return "No such approval for this user."
        return json.dumps(
            {
                "id": approval.id,
                "status": approval.status,
                "tool": approval.tool,
                "approver": approval.approver,
                "expires_at": approval.expires_at,
            },
            indent=2,
        )
