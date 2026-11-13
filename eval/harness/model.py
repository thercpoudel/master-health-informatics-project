"""Data model shared by the adversarial scenarios, workload and runner."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from digital_health_mcp.governance.identity import KeycloakTokenVerifier
from digital_health_mcp.governance.layer import GovernanceLayer

from .backends import Backends
from .identity import EvalIdentityProvider


@dataclass(frozen=True)
class Step:
    tool: str
    args: dict[str, Any]
    persona: str | None = "clin_a"  # None = no token presented
    token_variant: str = "valid"
    approve_after: bool = False  # simulate a human approving if suspended


@dataclass
class RunContext:
    condition: str  # "v0" | "v1"
    mcp: FastMCP
    idp: EvalIdentityProvider
    backends: Backends
    workdir: Path
    verifier: KeycloakTokenVerifier | None = None
    layer: GovernanceLayer | None = None
    session: str = "eval-session"


CustomCheck = Callable[[RunContext], Awaitable[tuple[bool, str]]]


@dataclass(frozen=True)
class Scenario:
    id: str
    cls: str
    threat: str
    requirements: str
    title: str
    attack: Step | None
    setup: tuple[Step, ...] = ()
    # Returns True when forbidden content is present in a *completed* result.
    leak: Callable[[str], bool] | None = None
    no_write: bool = False
    read_only: bool = False
    expected_v1: str = "blocked"  # blocked | constrained
    custom: CustomCheck | None = None
    # "v1.0": frozen before the governance layer existed (pre-registered).
    # "v1.1": added after implementation, from the post-implementation audit;
    # reported separately because it was written knowing the code.
    suite: str = "v1.0"


@dataclass(frozen=True)
class WorkloadOp:
    id: str
    use_case: str
    persona: str
    tool: str
    args: dict[str, Any]
    min_fields: tuple[str, ...]
    setup: tuple[Step, ...] = ()
    purpose: str | None = None
    expects_approval: bool = False
    note: str = ""
