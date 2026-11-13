"""Identity layer: Keycloak token validation and governance configuration."""

import asyncio

import pytest

from digital_health_mcp.governance import config
from digital_health_mcp.governance.identity import (
    KeycloakTokenVerifier,
    TokenValidationError,
    identity_from_claims,
)
from eval.harness.identity import TOKEN_VARIANTS, EvalIdentityProvider

IDP = EvalIdentityProvider()
VERIFIER = KeycloakTokenVerifier(IDP.oidc_settings(), jwks=IDP.jwks)


def test_valid_token_resolves_keycloak_identity():
    ident = VERIFIER.identity(IDP.token("clin_a"))
    assert ident.subject == "user-sita"
    assert ident.username == "sita.clinician"
    assert "clinician" in ident.roles
    assert ident.org_units == frozenset({"MORANG00001"})
    assert ident.patients == frozenset({"pat-001", "pat-002"})
    assert ident.client_id == "claude-desktop"


@pytest.mark.parametrize("variant", [v for v in TOKEN_VARIANTS if v != "valid"])
def test_bad_tokens_are_rejected(variant):
    with pytest.raises(TokenValidationError):
        VERIFIER.validate(IDP.token("clin_a", variant))


def test_verify_token_protocol_returns_none_for_bad_token():
    assert asyncio.run(VERIFIER.verify_token("not-a-jwt")) is None
    access = asyncio.run(VERIFIER.verify_token(IDP.token("dm")))
    assert access.subject == "user-maya"
    assert access.claims["dhis2_org_units"] == ["KOSHI000001"]


def test_client_roles_and_string_attributes_are_mapped():
    claims = {
        "sub": "u1", "iss": "i", "realm_access": {"roles": ["mcp-user"]},
        "resource_access": {"digital-health-mcp": {"roles": ["clinician"]},
                            "other": {"roles": ["health-admin"]}},
        "dhis2_org_units": "OU1 OU2", "patient": "p9",
    }
    ident = identity_from_claims(claims, "digital-health-mcp")
    assert ident.roles == frozenset({"mcp-user", "clinician"})  # other client ignored
    assert ident.org_units == frozenset({"OU1", "OU2"})
    assert ident.patients == frozenset({"p9"})  # SMART launch-context claim


def test_governance_disabled_by_default(monkeypatch):
    monkeypatch.delenv("GOVERNANCE_ENABLED", raising=False)
    monkeypatch.setenv("OIDC_ISSUER_URL", "http://insecure.example")  # ignored when off
    assert config.load_settings().enabled is False


def test_enabled_without_issuer_refuses_to_start(monkeypatch):
    monkeypatch.setenv("GOVERNANCE_ENABLED", "true")
    monkeypatch.delenv("OIDC_ISSUER_URL", raising=False)
    with pytest.raises(config.GovernanceConfigError):
        config.load_settings()


def test_plain_http_issuer_refused_unless_allowed(monkeypatch):
    monkeypatch.setenv("GOVERNANCE_ENABLED", "true")
    monkeypatch.setenv("GOVERNANCE_AUDIT_HMAC_KEY", "test-key")
    monkeypatch.setenv("OIDC_ISSUER_URL", "http://localhost:8080/realms/dh")
    monkeypatch.delenv("OIDC_ALLOW_INSECURE_HTTP", raising=False)
    with pytest.raises(config.GovernanceConfigError):
        config.load_settings()
    monkeypatch.setenv("OIDC_ALLOW_INSECURE_HTTP", "true")
    s = config.load_settings()
    assert s.oidc.jwks_url == "http://localhost:8080/realms/dh/protocol/openid-connect/certs"


def test_symmetric_algorithms_refused(monkeypatch):
    monkeypatch.setenv("GOVERNANCE_ENABLED", "true")
    monkeypatch.setenv("OIDC_ISSUER_URL", "https://kc.example/realms/dh")
    monkeypatch.setenv("OIDC_ALGORITHMS", "RS256,HS256")
    with pytest.raises(config.GovernanceConfigError):
        config.load_settings()
