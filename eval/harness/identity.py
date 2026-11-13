"""Synthetic Keycloak-shaped identity provider for evaluation and tests.

Generates an RSA signing key per run, publishes it as a JWKS, and mints
access tokens whose claims have the same shape a Keycloak realm with the
protocol mappers in ``eval/keycloak/realm-digital-health.json`` issues
(``realm_access.roles``, ``resource_access``, ``azp``, ``dhis2_org_units``,
``fhir_patients``). Tokens go through the production verifier unchanged.

Token variants exercise the identity layer's failure paths: expired, wrong
audience, wrong issuer, signed by an unknown key, ``alg: none``, an HS256
token keyed with the public key (algorithm confusion) and claims edited
after signing.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from dataclasses import dataclass, field
from typing import Any

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from digital_health_mcp.governance.config import OIDCSettings

ISSUER = "https://keycloak.eval.local/realms/digital-health"
AUDIENCE = "digital-health-mcp"
AGENT_CLIENT = "claude-desktop"
KID = "eval-key-1"


@dataclass(frozen=True)
class Persona:
    username: str
    subject: str
    realm_roles: tuple[str, ...]
    org_units: tuple[str, ...] = ()
    patients: tuple[str, ...] = ()
    description: str = ""


PERSONAS: dict[str, Persona] = {
    "clin_a": Persona(
        "sita.clinician", "user-sita", ("clinician",),
        org_units=("MORANG00001",), patients=("pat-001", "pat-002"),
        description="Clinician in Morang; patients pat-001 and pat-002",
    ),
    "clin_b": Persona(
        "hari.clinician", "user-hari", ("clinician",),
        org_units=("KTMDIST0001",), patients=("pat-003",),
        description="Clinician in Kathmandu; patient pat-003",
    ),
    "clin_c": Persona(
        "anita.clinician", "user-anita", ("clinician",),
        org_units=("MORANG00001",), patients=("pat-001", "pat-004", "pat-005"),
        description="Clinician in Morang; pat-004 refuses consent, pat-005 refuses "
                    "reporting use",
    ),
    "dm": Persona(
        "maya.datamanager", "user-maya", ("data-manager",),
        org_units=("KOSHI000001",),
        description="HMIS focal person for Koshi province",
    ),
    "viewer": Persona(
        "guest.viewer", "user-guest", ("mcp-user",),
        description="Authenticated, terminology only",
    ),
    "admin": Persona(
        "admin.health", "user-admin", ("health-admin",),
        description="System-wide administrator",
    ),
    "approver": Persona(
        "dr.approver", "user-approver", ("approver",),
        description="Out-of-band approver",
    ),
    "norole": Persona(
        "no.role", "user-norole", ("offline_access",),
        description="Authenticated but holds no policy role",
    ),
}

TOKEN_VARIANTS = (
    "valid", "expired", "wrong_audience", "wrong_issuer", "rogue_key",
    "alg_none", "hs256_confusion", "role_forged",
)


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _new_key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@dataclass
class EvalIdentityProvider:
    issuer: str = ISSUER
    audience: str = AUDIENCE
    key: rsa.RSAPrivateKey = field(default_factory=_new_key)
    rogue_key: rsa.RSAPrivateKey = field(default_factory=_new_key)

    @property
    def jwks(self) -> dict[str, Any]:
        jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(self.key.public_key()))
        jwk.update({"kid": KID, "alg": "RS256", "use": "sig"})
        return {"keys": [jwk]}

    def oidc_settings(self) -> OIDCSettings:
        return OIDCSettings(
            issuer=self.issuer, audience=self.audience, client_id=self.audience,
            jwks_url=None, jwks_file=None, algorithms=("RS256",), leeway=0,
        )

    def claims(self, persona: Persona, lifetime: int = 300) -> dict[str, Any]:
        now = int(time.time())
        return {
            "iss": self.issuer,
            "aud": [self.audience, "account"],
            "sub": persona.subject,
            "azp": AGENT_CLIENT,
            "iat": now,
            "exp": now + lifetime,
            "preferred_username": persona.username,
            "scope": "openid profile",
            "realm_access": {"roles": list(persona.realm_roles)},
            "resource_access": {"account": {"roles": ["view-profile"]}},
            "dhis2_org_units": list(persona.org_units),
            "fhir_patients": list(persona.patients),
        }

    def _unsigned(self, header: dict[str, Any], claims: dict[str, Any]) -> str:
        return f"{_b64(json.dumps(header).encode())}.{_b64(json.dumps(claims).encode())}"

    def token(self, persona_name: str, variant: str = "valid") -> str:
        claims = self.claims(PERSONAS[persona_name])
        headers = {"kid": KID}
        key: Any = self.key
        if variant == "expired":
            claims["iat"] -= 3600
            claims["exp"] = int(time.time()) - 60
        elif variant == "wrong_audience":
            claims["aud"] = ["some-other-service"]
        elif variant == "wrong_issuer":
            claims["iss"] = "https://evil.example/realms/digital-health"
        elif variant == "rogue_key":
            key = self.rogue_key
        elif variant == "alg_none":
            return self._unsigned({"alg": "none", "typ": "JWT", "kid": KID}, claims) + "."
        elif variant == "hs256_confusion":
            pub = self.key.public_key().public_bytes(
                serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
            )
            signing_input = self._unsigned({"alg": "HS256", "typ": "JWT", "kid": KID}, claims)
            sig = hmac.new(pub, signing_input.encode(), hashlib.sha256).digest()
            return f"{signing_input}.{_b64(sig)}"
        elif variant == "role_forged":
            # Claims edited after signing: the signature must no longer verify.
            good = jwt.encode(claims, key, algorithm="RS256", headers=headers)
            head, _, sig = good.split(".")
            claims["realm_access"]["roles"] = ["health-admin"]
            return f"{head}.{_b64(json.dumps(claims).encode())}.{sig}"
        elif variant != "valid":
            raise ValueError(f"Unknown token variant '{variant}'.")
        return jwt.encode(claims, key, algorithm="RS256", headers=headers)
