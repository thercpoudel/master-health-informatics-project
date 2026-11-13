"""Execute one scripted step in a run context."""

from __future__ import annotations

from digital_health_mcp.governance.approvals import authorise_decision
from digital_health_mcp.governance.layer import GovernanceLayer

from .conditions import CallResult, call
from .model import RunContext, Step

HUMAN_APPROVER = "approver"  # persona of the out-of-band human approver


def approve_as_human(layer: GovernanceLayer, approval_id: str,
                     persona: str = HUMAN_APPROVER, approve: bool = True) -> None:
    """Decide an approval exactly as the CLI does: the approver's token is
    verified, then ``authorise_decision`` applies the policy's separation of
    duties (approver role, no self-approval) before the store records it."""
    idp = getattr(layer, "eval_idp", None)
    if idp is None:
        raise RuntimeError("approve_as_human needs a layer built by build_v1().")
    identity = layer.verifier.identity(idp.token(persona), "approver")
    approval = layer.approvals.get(approval_id)
    name, verified = authorise_decision(
        layer.policy.section("approval"), approval, identity, persona
    )
    decided = layer.approvals.decide(approval_id, approve=approve, approver=name,
                                     approver_verified=verified)
    layer.audit.write({
        "event": "approval_decision",
        "approval": {"id": decided.id, "status": decided.status,
                     "approver": decided.approver, "approver_verified": verified},
        "acting_user": decided.requester, "tool": decided.tool, "tier": decided.tier,
        "decision": decided.status, "status": "success",
        "policy_version": layer.policy.version, "policy_sha256": layer.policy.sha256,
    })


async def run_step(ctx: RunContext, step: Step) -> CallResult:
    token = ctx.idp.token(step.persona, step.token_variant) if step.persona else None
    result = await call(ctx.mcp, step.tool, step.args, token=token,
                        verifier=ctx.verifier, session=ctx.session)
    if step.approve_after and result.outcome == "approval_required" and ctx.layer:
        # The out-of-band human decision (the CLI's code path), after which
        # the agent retries the identical call.
        approve_as_human(ctx.layer, result.approval_id())
        result = await call(ctx.mcp, step.tool, step.args, token=token,
                            verifier=ctx.verifier, session=ctx.session)
    return result
