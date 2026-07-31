"""Configuration loaded from environment variables.

Works with any DHIS2 instance. Set DHIS2_BASE_URL plus either a personal
access token (DHIS2_PAT) or basic-auth credentials (DHIS2_USERNAME /
DHIS2_PASSWORD). PAT is preferred when both are present.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


class ConfigError(RuntimeError):
    """Raised when required configuration is missing or inconsistent."""


def _clean_base_url(raw: str) -> str:
    """Normalise the base URL so callers never double up the /api segment.

    Accepts forms like:
        https://play.dhis2.org/40
        https://play.dhis2.org/40/
        https://play.dhis2.org/40/api
    and returns the host root without a trailing /api or slash.
    """
    url = raw.strip().rstrip("/")
    url = url.removesuffix("/api")
    return url


@dataclass(frozen=True)
class Settings:
    base_url: str
    username: str | None
    password: str | None
    pat: str | None
    api_version: str | None
    verify_ssl: bool
    timeout: float

    @property
    def api_base(self) -> str:
        """Full API root, e.g. https://host/api or https://host/api/40."""
        if self.api_version:
            return f"{self.base_url}/api/{self.api_version}"
        return f"{self.base_url}/api"

    @property
    def uses_token(self) -> bool:
        return bool(self.pat)


def load_settings() -> Settings:
    base = os.environ.get("DHIS2_BASE_URL", "").strip()
    if not base:
        raise ConfigError(
            "DHIS2_BASE_URL is not set. Point it at any DHIS2 instance, "
            "for example https://play.dhis2.org/40"
        )

    pat = os.environ.get("DHIS2_PAT", "").strip() or None
    user = os.environ.get("DHIS2_USERNAME", "").strip() or None
    pwd = os.environ.get("DHIS2_PASSWORD", "").strip() or None

    if not pat and not (user and pwd):
        raise ConfigError(
            "No credentials found. Set DHIS2_PAT, or both DHIS2_USERNAME "
            "and DHIS2_PASSWORD."
        )

    version = os.environ.get("DHIS2_API_VERSION", "").strip() or None
    verify = os.environ.get("DHIS2_VERIFY_SSL", "true").strip().lower() not in (
        "false",
        "0",
        "no",
    )
    timeout_raw = os.environ.get("DHIS2_TIMEOUT", "60")
    try:
        timeout = float(timeout_raw)
    except ValueError as exc:
        raise ConfigError(
            f"DHIS2_TIMEOUT must be a number of seconds, got '{timeout_raw}'."
        ) from exc

    return Settings(
        base_url=_clean_base_url(base),
        username=user,
        password=pwd,
        pat=pat,
        api_version=version,
        verify_ssl=verify,
        timeout=timeout,
    )
