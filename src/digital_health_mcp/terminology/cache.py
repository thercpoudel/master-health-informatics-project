"""A small async-safe, in-memory TTL cache for OCL GET responses.

OCL terminology data is large and changes slowly, while the same lookups
(orgs, source lists, popular concepts) are hit repeatedly within a session.
Caching GET responses cuts latency and load on the public server. The cache
is intentionally simple -- a process-local dict guarded by an ``asyncio.Lock``
-- because the connector is read-only and a stale entry is harmless for the
cache lifetime (default one hour).

Keys are built from the request method, path and sorted query parameters, so
two calls that differ only in parameter ordering share an entry. Expired
entries are evicted lazily on access and eagerly by :meth:`invalidate`.
"""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass
from typing import Any


@dataclass
class _Entry:
    value: Any
    expires_at: float


class ResponseCache:
    """Thread/async-safe TTL cache with basic statistics."""

    def __init__(self, *, enabled: bool = True, default_ttl: float = 3600.0) -> None:
        self._enabled = enabled
        self._default_ttl = default_ttl
        self._store: dict[str, _Entry] = {}
        self._lock = asyncio.Lock()
        self._hits = 0
        self._misses = 0

    @staticmethod
    def build_key(method: str, path: str, params: Any = None) -> str:
        """Deterministic cache key for a request."""
        if isinstance(params, dict):
            norm = tuple(sorted((str(k), str(v)) for k, v in params.items()))
        elif params:
            norm = tuple(sorted((str(k), str(v)) for k, v in params))
        else:
            norm = ()
        return f"{method.upper()} {path} {norm}"

    async def get(self, key: str) -> Any | None:
        """Return a live cached value, or ``None`` on miss/expiry."""
        if not self._enabled:
            return None
        async with self._lock:
            entry = self._store.get(key)
            if entry is None:
                self._misses += 1
                return None
            if entry.expires_at < time.monotonic():
                # Lazy eviction of an expired entry.
                del self._store[key]
                self._misses += 1
                return None
            self._hits += 1
            return entry.value

    async def set(self, key: str, value: Any, ttl: float | None = None) -> None:
        """Store a value with an optional per-entry TTL override."""
        if not self._enabled:
            return
        async with self._lock:
            self._store[key] = _Entry(
                value=value,
                expires_at=time.monotonic() + (ttl if ttl is not None else self._default_ttl),
            )

    async def invalidate(self, prefix: str | None = None) -> int:
        """Drop cached entries.

        With no argument the whole cache is cleared; with ``prefix`` only keys
        starting with it are removed (e.g. ``"GET /orgs/"``). Returns the
        number of entries evicted.
        """
        async with self._lock:
            if prefix is None:
                count = len(self._store)
                self._store.clear()
                return count
            keys = [k for k in self._store if k.startswith(prefix)]
            for k in keys:
                del self._store[k]
            return len(keys)

    def stats(self) -> dict[str, Any]:
        """Snapshot of cache configuration and hit/miss counters."""
        total = self._hits + self._misses
        return {
            "enabled": self._enabled,
            "entries": len(self._store),
            "hits": self._hits,
            "misses": self._misses,
            "hit_rate": round(self._hits / total, 3) if total else 0.0,
            "default_ttl_seconds": self._default_ttl,
        }
