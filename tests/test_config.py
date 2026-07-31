"""Tests that do not require a live DHIS2 instance."""

import importlib

import pytest

from digital_health_mcp.dhis2 import config


def test_clean_base_url_variants():
    assert config._clean_base_url("https://x.org/40/") == "https://x.org/40"
    assert config._clean_base_url("https://x.org/40/api") == "https://x.org/40"
    assert config._clean_base_url("https://x.org/api/") == "https://x.org"


def test_missing_url_raises(monkeypatch):
    monkeypatch.delenv("DHIS2_BASE_URL", raising=False)
    with pytest.raises(config.ConfigError):
        config.load_settings()


def test_missing_credentials_raises(monkeypatch):
    monkeypatch.setenv("DHIS2_BASE_URL", "https://x.org")
    monkeypatch.delenv("DHIS2_PAT", raising=False)
    monkeypatch.delenv("DHIS2_USERNAME", raising=False)
    monkeypatch.delenv("DHIS2_PASSWORD", raising=False)
    with pytest.raises(config.ConfigError):
        config.load_settings()


def test_pat_preferred(monkeypatch):
    monkeypatch.setenv("DHIS2_BASE_URL", "https://x.org/40")
    monkeypatch.setenv("DHIS2_PAT", "d2pat_abc")
    s = config.load_settings()
    assert s.uses_token
    assert s.api_base == "https://x.org/40/api"


def test_api_version_path(monkeypatch):
    monkeypatch.setenv("DHIS2_BASE_URL", "https://x.org")
    monkeypatch.setenv("DHIS2_USERNAME", "u")
    monkeypatch.setenv("DHIS2_PASSWORD", "p")
    monkeypatch.setenv("DHIS2_API_VERSION", "40")
    s = config.load_settings()
    assert s.api_base == "https://x.org/api/40"


def test_invalid_timeout_raises_config_error(monkeypatch):
    monkeypatch.setenv("DHIS2_BASE_URL", "https://x.org")
    monkeypatch.setenv("DHIS2_PAT", "d2pat_abc")
    monkeypatch.setenv("DHIS2_TIMEOUT", "not-a-number")
    with pytest.raises(config.ConfigError):
        config.load_settings()


def test_require_safe_segment_accepts_uid():
    from digital_health_mcp.dhis2.client import require_safe_segment

    assert require_safe_segment("ImspTQPwCqd", "org_unit_id") == "ImspTQPwCqd"


@pytest.mark.parametrize(
    "value", ["https://evil.example", "../metadata", "a/b", ""]
)
def test_require_safe_segment_rejects_unsafe_values(value):
    from digital_health_mcp.dhis2.client import DHIS2Error, require_safe_segment

    with pytest.raises(DHIS2Error):
        require_safe_segment(value, "org_unit_id")


def test_server_imports():
    # The whole tool graph (DHIS2 + FHIR) should import without a live
    # connection to either provider.
    mod = importlib.import_module("digital_health_mcp.server")
    assert mod.mcp.name == "digital-health"
