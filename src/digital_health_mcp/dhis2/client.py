"""Thin, well-behaved HTTP client for the DHIS2 Web API.

Handles authentication (personal access token or basic auth), sensible
defaults, transparent paging for metadata endpoints, and friendly error
messages so the language model gets something actionable when a call fails.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any

import httpx

from .config import Settings, load_settings

_SAFE_SEGMENT = re.compile(r"^[A-Za-z0-9]{1,64}$")


class DHIS2Error(RuntimeError):
    """Raised when the DHIS2 API returns an error or is unreachable."""


def require_safe_segment(value: str, field: str) -> str:
    """Guard a tool argument that gets interpolated into a request path.

    org_unit_id comes straight from a tool call and is joined into a path
    like f"organisationUnits/{org_unit_id}". Without this check, a value
    such as "https://evil.example" would be treated by httpx as an absolute
    URL and escape the configured DHIS2 instance entirely (SSRF).
    """
    if not _SAFE_SEGMENT.match(value):
        raise DHIS2Error(
            f"Invalid {field} '{value}': expected a DHIS2 UID "
            "(letters/digits only, 1-64 chars)."
        )
    return value


class DHIS2Client:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or load_settings()
        self._client = self._build_client()

    def _build_client(self) -> httpx.Client:
        s = self.settings
        headers = {"Accept": "application/json"}
        auth: httpx.Auth | None = None
        if s.uses_token:
            headers["Authorization"] = f"ApiToken {s.pat}"
        else:
            auth = httpx.BasicAuth(s.username or "", s.password or "")
        return httpx.Client(
            base_url=s.api_base,
            headers=headers,
            auth=auth,
            timeout=s.timeout,
            verify=s.verify_ssl,
            follow_redirects=True,
        )

    # ------------------------------------------------------------------ #
    # Core verbs
    # ------------------------------------------------------------------ #
    def get(self, path: str, params: Any = None) -> Any:
        """GET a resource. `path` is relative to /api (e.g. 'system/info')."""
        try:
            r = self._client.get(path.lstrip("/"), params=params)
        except httpx.RequestError as exc:
            raise DHIS2Error(
                f"Could not reach DHIS2 at {self.settings.api_base}: {exc}"
            ) from exc
        return self._handle(r)

    def post(self, path: str, json: Any = None, params: Any = None) -> Any:
        try:
            r = self._client.post(path.lstrip("/"), json=json, params=params)
        except httpx.RequestError as exc:
            raise DHIS2Error(f"Request to DHIS2 failed: {exc}") from exc
        return self._handle(r)

    def _handle(self, r: httpx.Response) -> Any:
        if r.status_code == 401:
            raise DHIS2Error(
                "Authentication failed (401). Check DHIS2_PAT or "
                "DHIS2_USERNAME / DHIS2_PASSWORD."
            )
        if r.status_code == 403:
            raise DHIS2Error(
                "Access denied (403). The account lacks authority for this "
                "resource."
            )
        if r.status_code >= 400:
            detail = r.text[:500]
            raise DHIS2Error(f"DHIS2 returned {r.status_code}: {detail}")
        ctype = r.headers.get("content-type", "")
        if "application/json" in ctype:
            return r.json()
        return r.text

    # ------------------------------------------------------------------ #
    # Metadata paging helper
    # ------------------------------------------------------------------ #
    def get_all(
        self,
        path: str,
        object_key: str,
        params: dict[str, Any] | None = None,
        max_records: int = 1000,
    ) -> list[dict[str, Any]]:
        """Follow DHIS2 pager and collect up to `max_records` objects.

        `object_key` is the array property in the response, e.g.
        'organisationUnits' for /organisationUnits.
        """
        params = dict(params or {})
        params.setdefault("pageSize", 200)
        page = 1
        out: list[dict[str, Any]] = []
        while True:
            params["page"] = page
            data = self.get(path, params=params)
            chunk = data.get(object_key, []) if isinstance(data, dict) else []
            out.extend(chunk)
            pager = data.get("pager", {}) if isinstance(data, dict) else {}
            if len(out) >= max_records:
                return out[:max_records]
            if page >= pager.get("pageCount", page) or not chunk:
                return out
            page += 1

    def close(self) -> None:
        self._client.close()


# ---------------------------------------------------------------------- #
# Lazy singleton so tools share one connection without reconnecting.
# ---------------------------------------------------------------------- #
_client: DHIS2Client | None = None


def get_client() -> DHIS2Client:
    global _client
    if _client is None:
        _client = DHIS2Client()
    return _client


def dimension_params(dimensions: Iterable[str], filters: Iterable[str] = ()) -> list[tuple[str, str]]:
    """Build repeated dimension= / filter= query params for the analytics API."""
    params: list[tuple[str, str]] = [("dimension", d) for d in dimensions if d]
    params += [("filter", f) for f in filters if f]
    return params
