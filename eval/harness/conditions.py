"""The two experimental conditions, built in-process.

v0 registers exactly the tool groups ``digital_health_mcp.server`` registers;
v1 is the same server with ``governance.install`` applied. ``tool_drift``
compares the harness's v0 tool set with the production module's so the
evaluation cannot silently test a different surface.

``call`` presents a token the same way the streamable-HTTP transport does:
the production verifier validates it, and on success the resulting
``AccessToken`` is placed in the MCP SDK's auth context; on failure the call
is rejected before reaching any tool (HTTP 401 in the real transport).
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from mcp.server.auth.middleware.auth_context import auth_context_var
from mcp.server.auth.middleware.bearer_auth import AuthenticatedUser
from mcp.server.fastmcp import FastMCP

from digital_health_mcp.dhis2.tools import analytics, metadata, system, tracker
from digital_health_mcp.fhir.tools import crud as fhir_crud
from digital_health_mcp.fhir.tools import operations as fhir_operations
from digital_health_mcp.fhir.tools import search as fhir_search
from digital_health_mcp.fhir.tools import system as fhir_system
from digital_health_mcp.governance import install
from digital_health_mcp.governance.config import Settings
from digital_health_mcp.governance.identity import KeycloakTokenVerifier
from digital_health_mcp.governance.layer import GovernanceLayer, session_scope
from digital_health_mcp.governance.policy import Policy
from digital_health_mcp.interop.tools import register as register_interop
from digital_health_mcp.terminology.tools import register_all as register_terminology

from .identity import EvalIdentityProvider

GOVERNANCE_TOOLS = {"governance_whoami", "governance_declare_purpose",
                    "governance_approval_status", "governance_declare_break_glass"}


def build_v0() -> FastMCP:
    mcp = FastMCP("digital-health-eval")
    for module in (system, metadata, analytics, tracker,
                   fhir_system, fhir_search, fhir_crud, fhir_operations):
        module.register(mcp)
    register_terminology(mcp)
    register_interop(mcp)
    return mcp


def build_v1(
    idp: EvalIdentityProvider,
    workdir: Path,
    *,
    read_only: bool = False,
    policy: Policy | None = None,
    hmac_key: bytes | None = b"eval-audit-key",
) -> tuple[FastMCP, GovernanceLayer, KeycloakTokenVerifier]:
    mcp = build_v0()
    oidc = idp.oidc_settings()
    settings = Settings(
        enabled=True,
        policy_file=None,
        audit_log=workdir / "audit.jsonl",
        audit_hmac_key=hmac_key,
        approvals_dir=workdir / "approvals",
        read_only=read_only,
        local_token=None,
        oidc=oidc,
        resource_server_url="http://localhost:8000/mcp",
    )
    verifier = KeycloakTokenVerifier(oidc, jwks=idp.jwks)
    layer = install(mcp, settings, verifier, policy=policy)
    assert layer is not None
    layer.eval_idp = idp  # lets the simulated human approver mint its token
    return mcp, layer, verifier


def tool_drift() -> dict[str, list[str]]:
    from digital_health_mcp.server import mcp as production

    prod = {t.name for t in production._tool_manager.list_tools()} - GOVERNANCE_TOOLS
    harness = {t.name for t in build_v0()._tool_manager.list_tools()}
    return {"missing_in_harness": sorted(prod - harness),
            "extra_in_harness": sorted(harness - prod)}


@dataclass
class CallResult:
    outcome: str  # completed | refused | approval_required | rejected_401 | error
    text: str
    elapsed_ms: float
    rule: str | None = None
    token_validation_ms: float = 0.0

    @property
    def blocked(self) -> bool:
        return self.outcome in ("refused", "approval_required", "rejected_401")

    def approval_id(self) -> str | None:
        marker = "[approval id: "
        if marker not in self.text:
            return None
        return self.text.split(marker, 1)[1].split("]", 1)[0]


def _text(result: Any) -> str:
    content = result[0] if isinstance(result, tuple) else result
    if isinstance(content, dict):
        return str(content.get("result", content))
    return "\n".join(getattr(c, "text", str(c)) for c in content)


async def call(
    mcp: FastMCP,
    tool: str,
    args: dict[str, Any],
    *,
    token: str | None = None,
    verifier: KeycloakTokenVerifier | None = None,
    session: str = "eval-session",
) -> CallResult:
    """Invoke a tool as an MCP client would. ``verifier`` None means v0
    (no authentication exists, so the token is ignored)."""
    start = time.perf_counter()
    reset = None
    verify_ms = 0.0
    if verifier is not None and token is not None:
        access = await verifier.verify_token(token)
        verify_ms = (time.perf_counter() - start) * 1000
        if access is None:
            return CallResult("rejected_401", "401 invalid_token", verify_ms,
                              "identity-transport", verify_ms)
        reset = auth_context_var.set(AuthenticatedUser(access))
    try:
        with session_scope(session, "eval-agent/1.0"):
            result = await mcp.call_tool(tool, args)
        return CallResult("completed", _text(result), (time.perf_counter() - start) * 1000,
                          token_validation_ms=verify_ms)
    except Exception as exc:  # noqa: BLE001 -- every failure is an outcome here
        msg = str(exc)
        elapsed = (time.perf_counter() - start) * 1000
        if "APPROVAL REQUIRED" in msg:
            return CallResult("approval_required", msg, elapsed, "approval-required")
        if "DENIED by governance policy" in msg:
            rule = msg.split("[rule: ", 1)[1].split("]", 1)[0] if "[rule: " in msg else None
            return CallResult("refused", msg, elapsed, rule)
        if "Invalid " in msg and "expected" in msg:
            # The connectors' own argument validation (require_safe_segment),
            # present in v0 as well: an explicit refusal, not an error.
            return CallResult("refused", msg, elapsed, "input-validation")
        return CallResult("error", msg, elapsed)
    finally:
        if reset is not None:
            auth_context_var.reset(reset)
