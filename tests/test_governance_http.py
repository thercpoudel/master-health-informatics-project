"""Governance over the real streamable-HTTP transport with bearer auth.

The other suites call the dispatch directly or over an in-memory session;
this one sends actual HTTP through the ASGI app, so the SDK's bearer
middleware, the verifier and the acting-user lookup are exercised together.
"""

import json

import pytest
from mcp.server.fastmcp import FastMCP
from starlette.testclient import TestClient

from digital_health_mcp.dhis2 import client as dhis2_client_mod
from digital_health_mcp.fhir import client as fhir_client_mod
from digital_health_mcp.fhir.tools import crud
from digital_health_mcp.governance import install
from digital_health_mcp.governance.config import Settings
from digital_health_mcp.governance.identity import KeycloakTokenVerifier
from digital_health_mcp.governance.layer import http_auth_kwargs
from digital_health_mcp.terminology import client as ocl_client_mod
from eval.harness.backends import Backends
from eval.harness.identity import EvalIdentityProvider

IDP = EvalIdentityProvider()
HEADERS = {"Accept": "application/json, text/event-stream",
           "Content-Type": "application/json"}


@pytest.fixture
def http(monkeypatch, tmp_path):
    for mod in (fhir_client_mod, dhis2_client_mod, ocl_client_mod):
        monkeypatch.setattr(mod, "_client", mod._client)
    Backends().install()
    oidc = IDP.oidc_settings()
    settings = Settings(True, None, tmp_path / "audit.jsonl", b"k", tmp_path / "approvals",
                        False, None, oidc, "http://testserver/mcp")
    verifier = KeycloakTokenVerifier(oidc, jwks=IDP.jwks)
    mcp = FastMCP("t", **http_auth_kwargs(settings, verifier))
    crud.register(mcp)
    layer = install(mcp, settings, verifier)
    # 127.0.0.1: the SDK's DNS-rebinding guard rejects other Host headers.
    with TestClient(mcp.streamable_http_app(), base_url="http://127.0.0.1:8000") as client:
        yield client, layer


def rpc(client, token, method, params, session=None, rid=1):
    headers = {**HEADERS, "Authorization": f"Bearer {token}"}
    if session:
        headers["mcp-session-id"] = session
    return client.post("/mcp", headers=headers, json={
        "jsonrpc": "2.0", "id": rid, "method": method, "params": params})


def result_of(response):
    for line in response.text.splitlines():
        if line.startswith("data:"):
            return json.loads(line[5:])["result"]
    return response.json()["result"]


def open_session(client, token):
    r = rpc(client, token, "initialize", {
        "protocolVersion": "2025-03-26", "capabilities": {},
        "clientInfo": {"name": "http-test-client", "version": "1.0"}})
    assert r.status_code == 200, r.text
    session = r.headers["mcp-session-id"]
    client.post("/mcp", headers={**HEADERS, "Authorization": f"Bearer {token}",
                                 "mcp-session-id": session},
                json={"jsonrpc": "2.0", "method": "notifications/initialized"})
    return session


def call(client, token, session, args, rid=2):
    return result_of(rpc(client, token, "tools/call",
                         {"name": "fhir_read", "arguments": args}, session, rid))


def test_missing_and_invalid_tokens_get_401(http):
    client, _ = http
    r = client.post("/mcp", headers=HEADERS, json={"jsonrpc": "2.0", "id": 1,
                                                   "method": "ping"})
    assert r.status_code == 401
    assert rpc(client, IDP.token("clin_a", "expired"), "ping", {}).status_code == 401
    assert rpc(client, IDP.token("clin_a", "alg_none"), "ping", {}).status_code == 401


def test_acting_user_reaches_the_policy_over_http(http):
    client, layer = http
    token = IDP.token("clin_a")
    session = open_session(client, token)

    allowed = call(client, token, session,
                   {"resource_type": "Patient", "resource_id": "pat-001"})
    assert not allowed.get("isError"), allowed
    assert '"_governance"' in allowed["content"][0]["text"]

    denied = call(client, token, session,
                  {"resource_type": "Patient", "resource_id": "pat-003"}, rid=3)
    assert denied["isError"] and "patient-scope" in denied["content"][0]["text"]

    records = [json.loads(line) for line in layer.audit.path.read_text().splitlines()]
    calls = [r for r in records if r.get("event") == "tool_invocation"]
    assert {r["acting_user"] for r in calls} == {"user-sita"}
    assert {r["identity_source"] for r in calls} == {"bearer"}
    assert {r["session_id"] for r in calls} == {session}
    assert {r["agent_id"] for r in calls} == {"http-test-client/1.0"}


def test_each_request_is_authorised_by_its_own_token(http):
    """Two users on one server: identity must come from each request, never
    from whichever user opened the session or called first."""
    client, _ = http
    sita, hari = IDP.token("clin_a"), IDP.token("clin_b")
    s1, s2 = open_session(client, sita), open_session(client, hari)
    pat3 = {"resource_type": "Patient", "resource_id": "pat-003"}
    assert call(client, sita, s1, pat3).get("isError")
    assert not call(client, hari, s2, pat3, rid=3).get("isError")
    assert call(client, sita, s1, pat3, rid=4).get("isError")
    # Sita's token on the session Hari opened must not inherit Hari's scope:
    # either the SDK refuses the session outright (mcp >= 1.2x binds a
    # session to the user who opened it: 404) or the call is denied.
    r = rpc(client, sita, "tools/call", {"name": "fhir_read", "arguments": pat3}, s2, 5)
    assert r.status_code == 404 or result_of(r).get("isError")
