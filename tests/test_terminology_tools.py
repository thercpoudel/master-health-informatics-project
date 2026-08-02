"""Tool and model tests for the terminology connector (HTTP mocked)."""

import asyncio
import json

import httpx
from mcp.server.fastmcp import FastMCP

from digital_health_mcp.terminology import client as client_mod
from digital_health_mcp.terminology.cache import ResponseCache
from digital_health_mcp.terminology.client import OCLClient
from digital_health_mcp.terminology.config import Settings
from digital_health_mcp.terminology.models import (
    summarize_mapping,
    summarize_source,
)
from digital_health_mcp.terminology.tools import (
    concepts,
    mappings,
    semantic,
    validation,
)
from digital_health_mcp.terminology.tools._util import parse_concept_url


def _settings() -> Settings:
    return Settings(
        base_url="https://ocl.test", api_path="/oclapi", token=None,
        verify_ssl=True, timeout=5.0, max_retries=0,
        cache_enabled=False, cache_timeout=0.0,
    )


def install_mock(monkeypatch, handler) -> None:
    """Point the shared get_client() singleton at a MockTransport."""
    settings = _settings()
    c = OCLClient(settings=settings, cache=ResponseCache(enabled=False))
    c._client = httpx.AsyncClient(
        base_url=settings.api_base, transport=httpx.MockTransport(handler)
    )
    monkeypatch.setattr(client_mod, "_client", c)


def build_mcp(*modules) -> FastMCP:
    m = FastMCP("test")
    for mod in modules:
        mod.register(m)
    return m


def call(m: FastMCP, name: str, args: dict) -> dict:
    res = asyncio.run(m.call_tool(name, args))
    text = res[0][0].text if isinstance(res, tuple) else res
    return json.loads(text)


# ----------------------------- models ---------------------------------- #
def test_summarize_source_prefers_id_over_short_code():
    out = summarize_source({"short_code": "SC", "name": "N", "source_type": "External"})
    assert out["id"] == "SC"
    assert out["source_type"] == "External"


def test_summarize_mapping_resolves_names():
    m = {
        "map_type": "SAME-AS", "from_concept_code": "1", "to_concept_code": "2",
        "from_concept_name_resolved": "Sex", "to_source_name": "SNOMEDCT",
    }
    out = summarize_mapping(m)
    assert out["from_concept_name"] == "Sex"
    assert out["to_source"] == "SNOMEDCT"


def test_parse_concept_url():
    parsed = parse_concept_url("/orgs/IHIMS/sources/OPTION/concepts/840720007/")
    assert parsed == {
        "owner_kind": "orgs", "owner": "IHIMS",
        "source": "OPTION", "code": "840720007",
    }


def test_parse_concept_url_bad_returns_none():
    assert parse_concept_url("/orgs/IHIMS/") is None


# ----------------------------- search ---------------------------------- #
def test_search_concept_returns_normalised(monkeypatch):
    def handler(request):
        return httpx.Response(
            200,
            json=[{"id": "840720007", "display_name": "Hypertension", "source": "OPTION"}],
            headers={"num_found": "1", "pages": "1", "page_number": "1"},
        )

    install_mock(monkeypatch, handler)
    m = build_mcp(concepts)
    out = call(m, "search_concept", {"query": "hypertension", "limit": 5})
    assert out["total_found"] == 1
    assert out["concepts"][0]["display_name"] == "Hypertension"


def test_search_by_code_exact_hit(monkeypatch):
    def handler(request):
        assert request.url.path.endswith("/concepts/840720007/")
        return httpx.Response(
            200,
            json={"id": "840720007", "display_name": "Hypertension", "names": []},
        )

    install_mock(monkeypatch, handler)
    m = build_mcp(concepts)
    out = call(m, "search_by_code", {"code": "840720007", "owner": "IHIMS", "source": "OPTION"})
    assert out["match"] == "exact"
    assert out["concept"]["id"] == "840720007"


# --------------------------- validation -------------------------------- #
def test_validate_code_missing(monkeypatch):
    install_mock(monkeypatch, lambda r: httpx.Response(404, json={"detail": "x"}))
    m = build_mcp(validation)
    out = call(m, "validate_code", {"owner": "IHIMS", "source": "RecDD", "code": "NOPE"})
    assert out["valid"] is False


def test_validate_code_present(monkeypatch):
    def handler(request):
        return httpx.Response(200, json={"display_name": "Sex", "retired": False})

    install_mock(monkeypatch, handler)
    m = build_mcp(validation)
    out = call(m, "validate_code", {"owner": "IHIMS", "source": "RecDD", "code": "263495000"})
    assert out["valid"] is True
    assert out["display_name"] == "Sex"


# ---------------------------- mappings --------------------------------- #
def test_find_equivalent(monkeypatch):
    def handler(request):
        assert request.url.params.get("mapType") == "SAME-AS"
        return httpx.Response(
            200,
            json=[{"map_type": "SAME-AS", "from_concept_code": "263495000",
                   "to_concept_code": "263495000", "to_source_name": "SNOMEDCT"}],
            headers={"num_found": "1", "pages": "1", "page_number": "1"},
        )

    install_mock(monkeypatch, handler)
    m = build_mcp(mappings)
    out = call(m, "find_equivalent", {"source": "RecDD", "code": "263495000"})
    assert out["relationship"] == "SAME-AS"
    assert out["equivalents"][0]["to_source"] == "SNOMEDCT"


# ---------------------------- semantic --------------------------------- #
def test_confidence_score_exact_match(monkeypatch):
    m = build_mcp(semantic)
    out = call(m, "confidence_score", {"term": "Hypertension", "candidate_name": "hypertension"})
    assert out["confidence"] == 1.0
    assert out["confidence_band"] == "high"


def test_suggest_mapping_ranks_by_similarity(monkeypatch):
    def handler(request):
        return httpx.Response(
            200,
            json=[
                {"id": "1", "display_name": "Gestational Hypertension", "source": "OPTION"},
                {"id": "2", "display_name": "Hypertension", "source": "OPTION"},
            ],
            headers={"num_found": "2", "pages": "1", "page_number": "1"},
        )

    install_mock(monkeypatch, handler)
    m = build_mcp(semantic)
    out = call(m, "suggest_mapping", {"term": "Hypertension", "limit": 5})
    # Exact-name candidate must rank first.
    assert out["candidates"][0]["display_name"] == "Hypertension"
    assert out["candidates"][0]["confidence"] >= out["candidates"][1]["confidence"]
