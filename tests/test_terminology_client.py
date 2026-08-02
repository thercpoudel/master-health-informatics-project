"""Client tests: pagination, retry, error mapping, caching, path safety.

HTTP is mocked with httpx.MockTransport so no live OCL server is needed.
Async calls are driven via asyncio.run to avoid a pytest-asyncio dependency.
"""

import asyncio

import httpx
import pytest

from digital_health_mcp.terminology.cache import ResponseCache
from digital_health_mcp.terminology.client import OCLClient, require_safe_segment
from digital_health_mcp.terminology.config import Settings
from digital_health_mcp.terminology.exceptions import (
    OCLAPIError,
    OCLAuthError,
    OCLConnectionError,
    OCLNotFoundError,
)


def _settings(**overrides) -> Settings:
    base = {
        "base_url": "https://ocl.test",
        "api_path": "/oclapi",
        "token": None,
        "verify_ssl": True,
        "timeout": 5.0,
        "max_retries": 2,
        "cache_enabled": True,
        "cache_timeout": 60.0,
    }
    base.update(overrides)
    return Settings(**base)


def make_client(handler, **overrides) -> OCLClient:
    """Build an OCLClient whose HTTP layer is a MockTransport."""
    settings = _settings(**overrides)
    client = OCLClient(
        settings=settings,
        cache=ResponseCache(
            enabled=settings.cache_enabled, default_ttl=settings.cache_timeout
        ),
    )
    client._client = httpx.AsyncClient(
        base_url=settings.api_base,
        transport=httpx.MockTransport(handler),
    )
    return client


def test_require_safe_segment_accepts_ocl_ids():
    assert require_safe_segment("HMIS5.9", "id") == "HMIS5.9"
    assert require_safe_segment("cs_provinces", "id") == "cs_provinces"
    assert require_safe_segment("840720007", "code") == "840720007"


@pytest.mark.parametrize(
    "value",
    ["https://evil.example", "../admin", "a/b", "x?y=1", "", "a" * 129],
)
def test_require_safe_segment_rejects_unsafe(value):
    with pytest.raises(OCLAPIError):
        require_safe_segment(value, "id")


def test_get_list_reads_pagination_headers():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json=[{"id": "IHIMS"}],
            headers={"num_found": "3", "num_returned": "1", "pages": "3", "page_number": "1"},
        )

    client = make_client(handler)
    items, meta = asyncio.run(client.get_list("/orgs/"))
    assert items == [{"id": "IHIMS"}]
    assert meta["num_found"] == 3
    assert meta["pages"] == 3


def test_paginate_walks_all_pages():
    def handler(request: httpx.Request) -> httpx.Response:
        page = int(request.url.params.get("page", "1"))
        return httpx.Response(
            200,
            json=[{"id": f"c{page}"}],
            headers={"num_found": "3", "pages": "3", "page_number": str(page)},
        )

    client = make_client(handler)
    items, meta = asyncio.run(
        client.paginate("/concepts/", max_records=10, page_size=1)
    )
    assert [i["id"] for i in items] == ["c1", "c2", "c3"]
    assert meta["collected"] == 3


def test_paginate_respects_max_records():
    def handler(request: httpx.Request) -> httpx.Response:
        page = int(request.url.params.get("page", "1"))
        return httpx.Response(
            200,
            json=[{"id": f"c{page}"}],
            headers={"num_found": "99", "pages": "99", "page_number": str(page)},
        )

    client = make_client(handler)
    items, _ = asyncio.run(client.paginate("/concepts/", max_records=2, page_size=1))
    assert len(items) == 2


def test_retry_then_success_on_503(monkeypatch):
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] < 2:
            return httpx.Response(503, text="busy")
        return httpx.Response(200, json=[{"id": "ok"}], headers={"num_found": "1"})

    # Zero the backoff so the test does not actually sleep.
    monkeypatch.setattr(
        "digital_health_mcp.terminology.client._backoff", lambda attempt: 0.0
    )
    client = make_client(handler, max_retries=3)
    items, _ = asyncio.run(client.get_list("/orgs/"))
    assert items == [{"id": "ok"}]
    assert calls["n"] == 2


def test_404_maps_to_not_found():
    client = make_client(lambda r: httpx.Response(404, json={"detail": "nope"}))
    with pytest.raises(OCLNotFoundError):
        asyncio.run(client.get("/orgs/x/"))


def test_401_maps_to_auth_error():
    client = make_client(lambda r: httpx.Response(401, text="denied"))
    with pytest.raises(OCLAuthError):
        asyncio.run(client.get("/orgs/"))


def test_connection_error_wrapped():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("boom")

    client = make_client(handler, max_retries=0)
    with pytest.raises(OCLConnectionError):
        asyncio.run(client.get("/orgs/"))


def test_cache_hit_avoids_second_request():
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(200, json={"id": "IHIMS"})

    client = make_client(handler)

    async def go():
        a = await client.get("/orgs/IHIMS/")
        b = await client.get("/orgs/IHIMS/")
        return a, b

    a, b = asyncio.run(go())
    assert a == b == {"id": "IHIMS"}
    assert calls["n"] == 1  # second call served from cache


def test_off_host_absolute_url_refused():
    client = make_client(lambda r: httpx.Response(200, json=[]))
    with pytest.raises(OCLAPIError):
        asyncio.run(client.get("https://evil.example/orgs/"))
