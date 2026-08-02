"""Tests for the terminology in-memory response cache."""

import asyncio

from digital_health_mcp.terminology.cache import ResponseCache


def test_key_is_order_independent():
    k1 = ResponseCache.build_key("GET", "/concepts/", {"q": "x", "limit": 5})
    k2 = ResponseCache.build_key("GET", "/concepts/", {"limit": 5, "q": "x"})
    assert k1 == k2


def test_set_get_roundtrip():
    async def go():
        c = ResponseCache(enabled=True, default_ttl=60)
        await c.set("k", {"v": 1})
        return await c.get("k")

    assert asyncio.run(go()) == {"v": 1}


def test_disabled_cache_never_stores():
    async def go():
        c = ResponseCache(enabled=False)
        await c.set("k", 1)
        return await c.get("k")

    assert asyncio.run(go()) is None


def test_expiry_evicts_entry():
    async def go():
        c = ResponseCache(enabled=True, default_ttl=0.0)
        await c.set("k", 1, ttl=-1)  # already expired
        return await c.get("k")

    assert asyncio.run(go()) is None


def test_invalidate_by_prefix():
    async def go():
        c = ResponseCache(enabled=True)
        await c.set("GET /orgs/ ()", 1)
        await c.set("GET /concepts/ ()", 2)
        removed = await c.invalidate("GET /orgs/")
        remaining = await c.get("GET /concepts/ ()")
        return removed, remaining

    removed, remaining = asyncio.run(go())
    assert removed == 1
    assert remaining == 2


def test_stats_track_hits_and_misses():
    async def go():
        c = ResponseCache(enabled=True)
        await c.get("missing")           # miss
        await c.set("hit", 1)
        await c.get("hit")               # hit
        return c.stats()

    stats = asyncio.run(go())
    assert stats["hits"] == 1
    assert stats["misses"] == 1
    assert stats["hit_rate"] == 0.5
