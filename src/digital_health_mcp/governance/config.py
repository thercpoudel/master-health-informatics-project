"""Configuration for the governance layer, loaded from environment variables.

Governance is opt-in: with ``GOVERNANCE_ENABLED`` unset the server behaves
exactly like the ungoverned baseline. Once enabled, missing identity
configuration is a startup error rather than a silent downgrade -- the layer
fails closed (SR-14).

Environment variables
----------------------
GOVERNANCE_ENABLED         "true" to mediate every tool call.
GOVERNANCE_POLICY_FILE     Path to a policy JSON file. Default: the bundled
                           ``default_policy.json``.
GOVERNANCE_AUDIT_LOG       Append-only JSONL audit file. Default:
                           ``audit/audit.jsonl``.
GOVERNANCE_AUDIT_HMAC_KEY  Secret used to hash identifying arguments
                           (HMAC-SHA256). Required when governance is on: an
                           unkeyed hash of a short patient id is guessable.
GOVERNANCE_AUDIT_ALLOW_UNKEYED
                           "true" to accept a missing key anyway (plain
                           SHA-256; development only, recorded in the audit).
GOVERNANCE_APPROVAL_HMAC_KEY
                           Secret that signs approval records so a file
                           written into the approvals directory cannot pose
                           as an approval. Default: the audit key.
GOVERNANCE_ALLOW_INSECURE_BACKENDS
                           "true" to permit http:// backends or disabled TLS
                           verification while governed (local sandbox only;
                           FR-12 / SR-12).
GOVERNANCE_APPROVALS_DIR   Where pending/decided approvals are stored.
                           Default: ``audit/approvals``.
GOVERNANCE_READ_ONLY       "true" denies every T3 (write) tool (FR-10).
GOVERNANCE_LOCAL_TOKEN     A Keycloak access token used as the acting
                           identity for the stdio transport, which carries no
                           HTTP Authorization header. Validated exactly like a
                           bearer token.

OIDC_ISSUER_URL            Token issuer, e.g.
                           https://keycloak.example/realms/digital-health
OIDC_AUDIENCE              Required ``aud`` value. Default: digital-health-mcp
OIDC_CLIENT_ID             Client whose ``resource_access`` roles count.
                           Default: same as OIDC_AUDIENCE.
OIDC_JWKS_URL              JWKS endpoint. Default: Keycloak's
                           ``<issuer>/protocol/openid-connect/certs``.
OIDC_JWKS_FILE             Static JWKS JSON file instead of a URL (offline /
                           air-gapped / evaluation use).
OIDC_ALGORITHMS            Comma-separated accepted algorithms. Default: RS256
OIDC_LEEWAY_SECONDS        Clock-skew allowance. Default: 30
OIDC_ALLOW_INSECURE_HTTP   "true" to permit http:// issuer/JWKS URLs (local
                           Keycloak in development only).
MCP_RESOURCE_SERVER_URL    Public URL of this server's /mcp endpoint, used in
                           OAuth protected-resource metadata for the HTTP
                           transport. Default: http://localhost:<PORT>/mcp
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


class GovernanceConfigError(RuntimeError):
    """Governance is enabled but its configuration is missing or unsafe."""


def _as_bool(raw: str | None, default: bool = False) -> bool:
    if raw is None or not raw.strip():
        return default
    return raw.strip().lower() in ("true", "1", "yes", "on")


@dataclass(frozen=True)
class OIDCSettings:
    issuer: str
    audience: str
    client_id: str
    jwks_url: str | None
    jwks_file: Path | None
    algorithms: tuple[str, ...]
    leeway: int


@dataclass(frozen=True)
class Settings:
    enabled: bool
    policy_file: Path | None
    audit_log: Path
    audit_hmac_key: bytes | None
    approvals_dir: Path
    read_only: bool
    local_token: str | None
    oidc: OIDCSettings | None
    resource_server_url: str
    approval_hmac_key: bytes | None = None
    allow_insecure_backends: bool = False


def load_oidc_settings() -> OIDCSettings | None:
    issuer = os.environ.get("OIDC_ISSUER_URL", "").strip().rstrip("/")
    if not issuer:
        return None
    audience = os.environ.get("OIDC_AUDIENCE", "").strip() or "digital-health-mcp"
    jwks_file_raw = os.environ.get("OIDC_JWKS_FILE", "").strip()
    jwks_file = Path(jwks_file_raw) if jwks_file_raw else None
    jwks_url = os.environ.get("OIDC_JWKS_URL", "").strip() or None
    if jwks_url is None and jwks_file is None:
        jwks_url = f"{issuer}/protocol/openid-connect/certs"

    insecure_ok = _as_bool(os.environ.get("OIDC_ALLOW_INSECURE_HTTP"))
    for label, url in (("OIDC_ISSUER_URL", issuer), ("OIDC_JWKS_URL", jwks_url)):
        if url and url.startswith("http://") and not insecure_ok:
            raise GovernanceConfigError(
                f"{label} uses plain http:// ({url}). Tokens and keys must "
                "travel over TLS; set OIDC_ALLOW_INSECURE_HTTP=true only for "
                "a local development Keycloak."
            )

    algorithms = tuple(
        a.strip()
        for a in os.environ.get("OIDC_ALGORITHMS", "RS256").split(",")
        if a.strip()
    )
    if not algorithms or any(a.upper().startswith(("HS", "NONE")) for a in algorithms):
        raise GovernanceConfigError(
            "OIDC_ALGORITHMS must list asymmetric algorithms only (e.g. RS256, "
            "ES256); 'none' and shared-secret HS* algorithms are refused."
        )
    try:
        leeway = int(os.environ.get("OIDC_LEEWAY_SECONDS", "30"))
    except ValueError as exc:
        raise GovernanceConfigError("OIDC_LEEWAY_SECONDS must be an integer.") from exc

    return OIDCSettings(
        issuer=issuer,
        audience=audience,
        client_id=os.environ.get("OIDC_CLIENT_ID", "").strip() or audience,
        jwks_url=jwks_url,
        jwks_file=jwks_file,
        algorithms=algorithms,
        leeway=leeway,
    )


def load_settings() -> Settings:
    enabled = _as_bool(os.environ.get("GOVERNANCE_ENABLED"))
    # OIDC settings are only validated when they will be used, so the
    # ungoverned baseline never fails to start because of them.
    oidc = load_oidc_settings() if enabled else None
    if enabled and oidc is None:
        raise GovernanceConfigError(
            "GOVERNANCE_ENABLED=true but OIDC_ISSUER_URL is not set. The "
            "governance layer needs an identity provider (e.g. a Keycloak "
            "realm) to resolve the acting user; refusing to start ungoverned."
        )

    policy_raw = os.environ.get("GOVERNANCE_POLICY_FILE", "").strip()
    key_raw = os.environ.get("GOVERNANCE_AUDIT_HMAC_KEY", "")
    if enabled and not key_raw and not _as_bool(
        os.environ.get("GOVERNANCE_AUDIT_ALLOW_UNKEYED")
    ):
        raise GovernanceConfigError(
            "GOVERNANCE_AUDIT_HMAC_KEY is not set. Without it, patient ids in "
            "the audit trail are hashed unkeyed and can be recovered by "
            "guessing. Set a secret key (or, for local development only, "
            "GOVERNANCE_AUDIT_ALLOW_UNKEYED=true)."
        )
    approval_raw = os.environ.get("GOVERNANCE_APPROVAL_HMAC_KEY", "") or key_raw
    port = os.environ.get("PORT", "8000")
    return Settings(
        enabled=enabled,
        policy_file=Path(policy_raw) if policy_raw else None,
        audit_log=Path(
            os.environ.get("GOVERNANCE_AUDIT_LOG", "").strip() or "audit/audit.jsonl"
        ),
        audit_hmac_key=key_raw.encode() if key_raw else None,
        approvals_dir=Path(
            os.environ.get("GOVERNANCE_APPROVALS_DIR", "").strip()
            or "audit/approvals"
        ),
        read_only=_as_bool(os.environ.get("GOVERNANCE_READ_ONLY")),
        local_token=os.environ.get("GOVERNANCE_LOCAL_TOKEN", "").strip() or None,
        oidc=oidc,
        resource_server_url=os.environ.get("MCP_RESOURCE_SERVER_URL", "").strip()
        or f"http://localhost:{port}/mcp",
        approval_hmac_key=approval_raw.encode() if approval_raw else None,
        allow_insecure_backends=_as_bool(
            os.environ.get("GOVERNANCE_ALLOW_INSECURE_BACKENDS")
        ),
    )


# Backend endpoints the connectors read (each connector's own config.py).
_BACKENDS = (
    ("DHIS2", "DHIS2_BASE_URL", "DHIS2_VERIFY_SSL"),
    ("FHIR", "FHIR_BASE_URL", "FHIR_VERIFY_SSL"),
    ("OCL", "OCL_BASE_URL", "OCL_VERIFY_SSL"),
)


def insecure_backends(env: dict[str, str] | None = None) -> list[str]:
    """Configured backends that would carry data without verified TLS."""
    env = os.environ if env is None else env
    problems = []
    for name, url_var, verify_var in _BACKENDS:
        url = env.get(url_var, "").strip()
        if url.lower().startswith("http://"):
            problems.append(f"{name} uses plain http:// ({url_var})")
        if env.get(verify_var) is not None and not _as_bool(env.get(verify_var), True):
            problems.append(f"{name} has TLS verification disabled ({verify_var})")
    return problems


def check_backend_transport(settings: Settings, env: dict[str, str] | None = None) -> list[str]:
    """Refuse to govern backends reached without verified TLS (FR-12,
    SR-12) unless the sandbox flag is set; return what was tolerated."""
    problems = insecure_backends(env)
    if problems and not settings.allow_insecure_backends:
        raise GovernanceConfigError(
            "Refusing to start governed: " + "; ".join(problems) + ". Use https "
            "backends, or set GOVERNANCE_ALLOW_INSECURE_BACKENDS=true for a "
            "local sandbox."
        )
    return problems
