"""Configuration for the Nepal OCL terminology connector.

Loaded from environment variables. The only meaningful default is the base
URL, which points at Nepal's public OCL. Because that server is public, no
credentials are required; an optional bearer token (``OCL_TOKEN``) is
supported purely so the same connector can be aimed at a private OCL
deployment later without code changes.

Environment variables
----------------------
OCL_BASE_URL      Site root of the OCL deployment.
                  Default: https://ocl.hmis.gov.np
OCL_API_PATH      Path prefix of the REST API under the site root.
                  Default: /oclapi  (Nepal OCL serves its API there; the web
                  app is on the root itself)
OCL_TOKEN         Optional OCL API token for private deployments.
OCL_VERIFY_SSL    "false" to disable TLS verification (self-signed certs).
OCL_REQUEST_TIMEOUT   Per-request timeout in seconds. Default: 30
OCL_MAX_RETRIES   Retries for transient network/5xx failures. Default: 3
OCL_CACHE_ENABLED "false" to disable the in-memory response cache.
OCL_CACHE_TIMEOUT Cache entry lifetime in seconds. Default: 3600
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from .exceptions import OCLConfigError

DEFAULT_BASE_URL = "https://ocl.hmis.gov.np"
DEFAULT_API_PATH = "/oclapi"


def _clean_base_url(raw: str) -> str:
    """Strip trailing slashes from the configured site root.

    Accepts ``https://ocl.hmis.gov.np`` or ``https://ocl.hmis.gov.np/`` and
    returns the root with no trailing slash.
    """
    return raw.strip().rstrip("/")


def _clean_api_path(raw: str) -> str:
    """Normalise the API path to a leading-slash, no-trailing-slash segment.

    ``oclapi`` / ``/oclapi`` / ``/oclapi/`` all become ``/oclapi``; an empty
    value (API served at the site root) becomes ``""``.
    """
    path = raw.strip().strip("/")
    return f"/{path}" if path else ""


def _as_bool(raw: str | None, default: bool) -> bool:
    if raw is None:
        return default
    return raw.strip().lower() not in ("false", "0", "no", "off", "")


@dataclass(frozen=True)
class Settings:
    """Immutable, validated configuration snapshot."""

    base_url: str
    api_path: str
    token: str | None
    verify_ssl: bool
    timeout: float
    max_retries: int
    cache_enabled: bool
    cache_timeout: float

    @property
    def api_base(self) -> str:
        """Full REST API root, e.g. ``https://ocl.hmis.gov.np/oclapi``."""
        return f"{self.base_url}{self.api_path}"

    @property
    def uses_token(self) -> bool:
        return bool(self.token)


def _float_env(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    try:
        return float(raw)
    except ValueError as exc:
        raise OCLConfigError(
            f"{name} must be a number, got '{raw}'."
        ) from exc


def _int_env(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise OCLConfigError(
            f"{name} must be an integer, got '{raw}'."
        ) from exc


def load_settings() -> Settings:
    """Build a :class:`Settings` from the environment.

    Never raises for a missing base URL -- it falls back to Nepal's public
    OCL -- so the connector works out of the box with zero configuration.
    """
    base = os.environ.get("OCL_BASE_URL", "").strip() or DEFAULT_BASE_URL
    api_path_raw = os.environ.get("OCL_API_PATH")
    api_path = (
        _clean_api_path(api_path_raw)
        if api_path_raw is not None
        else DEFAULT_API_PATH
    )

    timeout = _float_env("OCL_REQUEST_TIMEOUT", 30.0)
    max_retries = _int_env("OCL_MAX_RETRIES", 3)
    if max_retries < 0:
        raise OCLConfigError("OCL_MAX_RETRIES must be >= 0.")

    return Settings(
        base_url=_clean_base_url(base),
        api_path=api_path,
        token=os.environ.get("OCL_TOKEN", "").strip() or None,
        verify_ssl=_as_bool(os.environ.get("OCL_VERIFY_SSL"), True),
        timeout=timeout,
        max_retries=max_retries,
        cache_enabled=_as_bool(os.environ.get("OCL_CACHE_ENABLED"), True),
        cache_timeout=_float_env("OCL_CACHE_TIMEOUT", 3600.0),
    )
