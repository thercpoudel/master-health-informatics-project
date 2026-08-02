"""Async HTTP client for the OCL (Open Concept Lab) REST API.

Responsibilities:

* one pooled :class:`httpx.AsyncClient` shared by every tool (connection reuse);
* optional bearer-token auth for private deployments (public OCL needs none);
* automatic retry with exponential backoff for transient network / 5xx errors;
* transparent GET response caching via :class:`ResponseCache`;
* header-driven pagination (OCL returns ``num_found`` / ``pages`` /
  ``page_number`` in the response headers and the payload as a bare JSON list);
* mapping every failure onto the connector's :mod:`exceptions` hierarchy so
  tools return actionable messages instead of raw tracebacks.

The client is read-only: it exposes ``get`` / ``get_list`` / ``paginate`` and
deliberately defines no POST/PUT/DELETE verbs.
"""

from __future__ import annotations

import asyncio
import logging
import re
from typing import Any
from urllib.parse import urlparse

import httpx

from .cache import ResponseCache
from .config import Settings, load_settings
from .exceptions import (
    OCLAPIError,
    OCLAuthError,
    OCLConnectionError,
    OCLNotFoundError,
)

logger = logging.getLogger("digital_health_mcp.terminology")

# OCL identifiers (org ids, source short codes, concept codes, collection ids)
# are made of letters, digits and the punctuation seen across Nepal OCL such as
# ``cs_provinces``, ``HMIS5.9`` and ``840720007``. This guard stops a value
# like ``https://evil.example`` (which httpx would treat as an absolute URL and
# follow off the configured host -- an SSRF) or ``../admin`` from being
# interpolated into a request path.
_SAFE_SEGMENT = re.compile(r"^[A-Za-z0-9._-]{1,128}$")

# Status codes worth retrying: transient upstream / gateway conditions.
_RETRYABLE_STATUS = frozenset({502, 503, 504})


def require_safe_segment(value: str, field: str) -> str:
    """Validate a path segment coming from a tool argument.

    Returns the value unchanged when safe; raises :class:`OCLAPIError`
    otherwise. Use this for every org id, source code, collection id and
    concept code that is joined into a request path.
    """
    if not isinstance(value, str) or not _SAFE_SEGMENT.match(value):
        raise OCLAPIError(
            400,
            f"Invalid {field} '{value}': expected an OCL identifier "
            "(letters, digits, '.', '_' or '-'; 1-128 chars).",
        )
    return value


class OCLClient:
    """Thin async wrapper around the OCL REST API."""

    def __init__(
        self,
        settings: Settings | None = None,
        cache: ResponseCache | None = None,
    ) -> None:
        self.settings = settings or load_settings()
        self.cache = cache or ResponseCache(
            enabled=self.settings.cache_enabled,
            default_ttl=self.settings.cache_timeout,
        )
        self._client: httpx.AsyncClient | None = None
        self._client_lock = asyncio.Lock()

    # ------------------------------------------------------------------ #
    # Connection management
    # ------------------------------------------------------------------ #
    async def _get_http(self) -> httpx.AsyncClient:
        """Lazily build the pooled AsyncClient inside the running loop."""
        if self._client is not None:
            return self._client
        async with self._client_lock:
            if self._client is None:
                s = self.settings
                headers = {"Accept": "application/json"}
                if s.uses_token:
                    headers["Authorization"] = f"Token {s.token}"
                self._client = httpx.AsyncClient(
                    base_url=s.api_base,
                    headers=headers,
                    timeout=s.timeout,
                    verify=s.verify_ssl,
                    follow_redirects=True,
                    limits=httpx.Limits(
                        max_connections=20, max_keepalive_connections=10
                    ),
                )
        return self._client

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    # ------------------------------------------------------------------ #
    # Core request with retry
    # ------------------------------------------------------------------ #
    def _guard_absolute(self, path: str) -> str:
        """Reject cross-host absolute URLs; keep same-host paths only.

        Pagination links from OCL are relative, but be defensive: if an
        absolute URL ever appears, only allow it when it targets the
        configured host.
        """
        if path.startswith(("http://", "https://")):
            allowed = urlparse(self.settings.base_url).netloc
            if urlparse(path).netloc != allowed:
                raise OCLAPIError(400, f"Refusing off-host request to {path!r}.")
            return path
        return path.lstrip("/")

    async def _request(
        self, method: str, path: str, params: Any = None
    ) -> httpx.Response:
        client = await self._get_http()
        safe_path = self._guard_absolute(path)
        last_exc: Exception | None = None
        for attempt in range(self.settings.max_retries + 1):
            try:
                logger.debug(
                    "OCL %s %s params=%s (attempt %d)",
                    method, path, params, attempt + 1,
                )
                response = await client.request(method, safe_path, params=params)
            except httpx.RequestError as exc:
                last_exc = exc
                if attempt < self.settings.max_retries:
                    await asyncio.sleep(_backoff(attempt))
                    continue
                raise OCLConnectionError(
                    f"Could not reach OCL at {self.settings.api_base}: {exc}"
                ) from exc

            if (
                response.status_code in _RETRYABLE_STATUS
                and attempt < self.settings.max_retries
            ):
                logger.warning(
                    "OCL %s %s -> %d, retrying", method, path, response.status_code
                )
                await asyncio.sleep(_backoff(attempt))
                continue
            return response

        # Only reached if the loop exhausts retries on RequestError.
        raise OCLConnectionError(
            f"Could not reach OCL at {self.settings.api_base}: {last_exc}"
        )

    @staticmethod
    def _raise_for_status(response: httpx.Response) -> None:
        code = response.status_code
        if code < 400:
            return
        if code in (401, 403):
            raise OCLAuthError(
                f"OCL authentication/authorization failed ({code}). Nepal OCL "
                "is public; if you set OCL_TOKEN for a private deployment, "
                "check it is valid."
            )
        if code == 404:
            raise OCLNotFoundError("Not found (404): no such resource on OCL.")
        raise OCLAPIError(code, _short_detail(response))

    # ------------------------------------------------------------------ #
    # Public read verbs
    # ------------------------------------------------------------------ #
    async def get(self, path: str, params: Any = None, use_cache: bool = True) -> Any:
        """GET ``path`` (relative to the API root) and return parsed JSON.

        Successful responses are cached under a method+path+params key when
        caching is enabled and ``use_cache`` is true.
        """
        key = ResponseCache.build_key("GET", path, params)
        if use_cache:
            cached = await self.cache.get(key)
            if cached is not None:
                return cached

        response = await self._request("GET", path, params=params)
        self._raise_for_status(response)
        data = _parse_body(response)
        if use_cache:
            await self.cache.set(key, data)
        return data

    async def get_list(
        self, path: str, params: Any = None, use_cache: bool = True
    ) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        """GET a list endpoint, returning ``(items, meta)``.

        ``meta`` carries the pagination counters OCL sends as response
        headers: ``num_found``, ``num_returned``, ``pages``, ``page_number``.
        The body itself is a bare JSON array.
        """
        key = ResponseCache.build_key("GET-LIST", path, params)
        if use_cache:
            cached = await self.cache.get(key)
            if cached is not None:
                return cached

        response = await self._request("GET", path, params=params)
        self._raise_for_status(response)
        data = _parse_body(response)
        items = data if isinstance(data, list) else data.get("results", [])
        meta = _pagination_meta(response)
        result = (items, meta)
        if use_cache:
            await self.cache.set(key, result)
        return result

    async def paginate(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        max_records: int = 100,
        page_size: int = 100,
    ) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        """Collect up to ``max_records`` items across OCL pages.

        Walks ``page=1,2,...`` using ``limit=page_size`` until either
        ``max_records`` is reached or the reported page count is exhausted.
        Returns ``(items, meta)`` where ``meta`` reflects the first page's
        totals (``num_found`` / ``pages``) plus the number actually collected.
        """
        query = dict(params or {})
        query["limit"] = min(page_size, max_records)
        collected: list[dict[str, Any]] = []
        first_meta: dict[str, Any] = {}
        page = 1
        while True:
            query["page"] = page
            items, meta = await self.get_list(path, params=query)
            if page == 1:
                first_meta = dict(meta)
            collected.extend(items)
            total_pages = meta.get("pages") or page
            if len(collected) >= max_records or page >= total_pages or not items:
                break
            page += 1
        first_meta["collected"] = min(len(collected), max_records)
        return collected[:max_records], first_meta


def _backoff(attempt: int) -> float:
    """Exponential backoff: 0.5s, 1s, 2s, ... capped at 8s."""
    return min(0.5 * (2**attempt), 8.0)


def _parse_body(response: httpx.Response) -> Any:
    if response.status_code == 204 or not response.content:
        return {}
    ctype = response.headers.get("content-type", "")
    if "json" in ctype:
        try:
            return response.json()
        except ValueError:
            return response.text
    return response.text


def _pagination_meta(response: httpx.Response) -> dict[str, Any]:
    h = response.headers

    def _int(name: str) -> int | None:
        raw = h.get(name)
        try:
            return int(raw) if raw is not None else None
        except ValueError:
            return None

    return {
        "num_found": _int("num_found"),
        "num_returned": _int("num_returned"),
        "pages": _int("pages"),
        "page_number": _int("page_number"),
    }


def _short_detail(response: httpx.Response) -> str:
    try:
        body = response.json()
    except ValueError:
        return response.text[:400]
    if isinstance(body, dict):
        for key in ("detail", "error", "errors", "message"):
            if body.get(key):
                return str(body[key])[:400]
    return str(body)[:400]


# ---------------------------------------------------------------------- #
# Lazy singleton so every tool shares one pooled connection + cache.
# ---------------------------------------------------------------------- #
_client: OCLClient | None = None


def get_client() -> OCLClient:
    global _client
    if _client is None:
        _client = OCLClient()
    return _client


def reset_client() -> None:
    """Drop the singleton (used by tests to pick up fresh settings)."""
    global _client
    _client = None
