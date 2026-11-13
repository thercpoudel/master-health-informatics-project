"""Identity layer (component 1): Keycloak / OIDC access-token validation.

The acting human is established from a signed access token, never from the
backend credential the connectors use. The verifier checks signature (against
the realm's JWKS), expiry, not-before, issuer and audience, and refuses
symmetric or unsigned algorithms. It implements the MCP SDK ``TokenVerifier``
protocol, so the same object protects the streamable-HTTP transport's bearer
auth and validates ``GOVERNANCE_LOCAL_TOKEN`` for stdio.

Keycloak claim mapping
----------------------
roles      ``realm_access.roles`` plus ``resource_access[<client>].roles``
scopes     ``scope`` (space separated)
org units  ``dhis2_org_units``  -- user-attribute protocol mapper (multivalued)
patients   ``fhir_patients``    -- user-attribute protocol mapper (multivalued)
           plus the SMART-on-FHIR launch-context ``patient`` claim
agent      ``azp`` -- the OAuth client the user authorised (the MCP host app)
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any

import jwt
from mcp.server.auth.provider import AccessToken

from .config import OIDCSettings

ORG_UNIT_CLAIM = "dhis2_org_units"
PATIENT_CLAIM = "fhir_patients"
SMART_PATIENT_CLAIM = "patient"


class TokenValidationError(Exception):
    """The presented token is malformed, unsigned, expired or not for us."""


@dataclass(frozen=True)
class Identity:
    """The resolved acting user for one invocation."""

    subject: str
    username: str | None
    issuer: str
    client_id: str | None
    roles: frozenset[str] = field(default_factory=frozenset)
    scopes: frozenset[str] = field(default_factory=frozenset)
    org_units: frozenset[str] = field(default_factory=frozenset)
    patients: frozenset[str] = field(default_factory=frozenset)
    source: str = "bearer"

    def public_view(self) -> dict[str, Any]:
        return {
            "subject": self.subject,
            "username": self.username,
            "issuer": self.issuer,
            "client_id": self.client_id,
            "roles": sorted(self.roles),
            "scopes": sorted(self.scopes),
            "org_units": sorted(self.org_units),
            "patients": sorted(self.patients),
            "source": self.source,
        }


def _as_list(value: Any) -> list[str]:
    """Keycloak multivalued attributes arrive as a list, a single string, or a
    space/comma separated string depending on mapper configuration."""
    if value is None:
        return []
    if isinstance(value, str):
        return [v for v in value.replace(",", " ").split() if v]
    if isinstance(value, Iterable):
        return [str(v) for v in value if v]
    return [str(value)]


def identity_from_claims(
    claims: dict[str, Any], client_id: str, source: str = "bearer"
) -> Identity:
    roles = set(_as_list((claims.get("realm_access") or {}).get("roles")))
    resource_access = claims.get("resource_access") or {}
    roles |= set(_as_list((resource_access.get(client_id) or {}).get("roles")))
    patients = set(_as_list(claims.get(PATIENT_CLAIM)))
    patients |= set(_as_list(claims.get(SMART_PATIENT_CLAIM)))
    return Identity(
        subject=str(claims["sub"]),
        username=claims.get("preferred_username"),
        issuer=str(claims.get("iss", "")),
        client_id=claims.get("azp"),
        roles=frozenset(roles),
        scopes=frozenset(_as_list(claims.get("scope"))),
        org_units=frozenset(_as_list(claims.get(ORG_UNIT_CLAIM))),
        patients=frozenset(patients),
        source=source,
    )


class KeycloakTokenVerifier:
    """Validate Keycloak (or any OIDC) access tokens against a JWKS."""

    def __init__(self, settings: OIDCSettings, jwks: dict[str, Any] | None = None):
        self.settings = settings
        self._static_keys: dict[str, Any] | None = None
        self._jwk_client: jwt.PyJWKClient | None = None
        if jwks is None and settings.jwks_file is not None:
            jwks = json.loads(settings.jwks_file.read_text())
        if jwks is not None:
            key_set = jwt.PyJWKSet.from_dict(jwks)
            self._static_keys = {k.key_id: k for k in key_set.keys}
        elif settings.jwks_url:
            self._jwk_client = jwt.PyJWKClient(
                settings.jwks_url, cache_keys=True, lifespan=300
            )
        else:  # pragma: no cover - config.py guarantees one of the two
            raise TokenValidationError("No JWKS source configured.")

    def _signing_key(self, token: str) -> Any:
        try:
            header = jwt.get_unverified_header(token)
        except jwt.PyJWTError as exc:
            raise TokenValidationError(f"Malformed token: {exc}") from exc
        alg = header.get("alg", "")
        if alg not in self.settings.algorithms:
            raise TokenValidationError(f"Token algorithm '{alg}' is not accepted.")
        if self._static_keys is not None:
            kid = header.get("kid")
            key = self._static_keys.get(kid)
            if key is None:
                raise TokenValidationError(f"Unknown signing key id '{kid}'.")
            return key.key
        try:
            return self._jwk_client.get_signing_key_from_jwt(token).key
        except jwt.PyJWTError as exc:
            raise TokenValidationError(f"Could not resolve signing key: {exc}") from exc

    def validate(self, token: str) -> dict[str, Any]:
        """Return verified claims or raise :class:`TokenValidationError`."""
        key = self._signing_key(token)
        try:
            return jwt.decode(
                token,
                key,
                algorithms=list(self.settings.algorithms),
                audience=self.settings.audience,
                issuer=self.settings.issuer,
                leeway=self.settings.leeway,
                options={"require": ["exp", "iat", "iss", "sub", "aud"]},
            )
        except jwt.PyJWTError as exc:
            raise TokenValidationError(f"Token rejected: {exc}") from exc

    def identity(self, token: str, source: str = "bearer") -> Identity:
        return identity_from_claims(
            self.validate(token), self.settings.client_id, source=source
        )

    async def verify_token(self, token: str) -> AccessToken | None:
        """MCP ``TokenVerifier`` protocol: None means 401 to the client."""
        try:
            # JWKS fetches are blocking network I/O; keep them off the loop.
            claims = await asyncio.to_thread(self.validate, token)
        except TokenValidationError:
            return None
        return AccessToken(
            token=token,
            client_id=str(claims.get("azp") or "unknown"),
            scopes=_as_list(claims.get("scope")),
            expires_at=int(claims["exp"]),
            subject=str(claims["sub"]),
            claims=claims,
        )
