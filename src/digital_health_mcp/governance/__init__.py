"""Governance layer: identity, policy, approval, response gating and audit.

Implements the mediation layer specified in thesis Chapter 5 on top of the
existing connectors without modifying any tool body (FR-01). Every tool
invocation is intercepted at the single dispatch point FastMCP routes all
calls through (``ToolManager.call_tool``) and passes, in order, through:

  (1) identity      -- Keycloak / OIDC bearer token validated against JWKS
  (2) policy (PDP)  -- tier x role, org-unit and patient scope, volume
  (3) request gate  -- applies the decision, binds scope parameters
  (4) approval gate -- human assent for T3 writes, bulk reads, tainted escalation
  (6) execution     -- the unchanged connector tool
  (7) response gate -- patient-scope filtering, minimisation, provenance, caps
  (8) audit sink    -- append-only, hash-chained, permits AND denials

The layer is disabled unless ``GOVERNANCE_ENABLED=true``, so the baseline
(v0) behaviour of the server is preserved exactly when it is not configured.
"""

from .layer import GovernanceLayer, install

__all__ = ["GovernanceLayer", "install"]
