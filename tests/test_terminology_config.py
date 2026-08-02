"""Config tests for the terminology connector (no live server needed)."""

import pytest

from digital_health_mcp.terminology import config
from digital_health_mcp.terminology.exceptions import OCLConfigError


def test_defaults_to_public_nepal_ocl(monkeypatch):
    for var in (
        "OCL_BASE_URL", "OCL_API_PATH", "OCL_TOKEN", "OCL_VERIFY_SSL",
        "OCL_REQUEST_TIMEOUT", "OCL_MAX_RETRIES", "OCL_CACHE_ENABLED",
        "OCL_CACHE_TIMEOUT",
    ):
        monkeypatch.delenv(var, raising=False)
    s = config.load_settings()
    assert s.base_url == "https://ocl.hmis.gov.np"
    assert s.api_path == "/oclapi"
    assert s.api_base == "https://ocl.hmis.gov.np/oclapi"
    assert s.uses_token is False
    assert s.verify_ssl is True
    assert s.cache_enabled is True
    assert s.cache_timeout == 3600.0


def test_base_url_and_api_path_normalisation(monkeypatch):
    monkeypatch.setenv("OCL_BASE_URL", "https://my.ocl.org/")
    monkeypatch.setenv("OCL_API_PATH", "api/v2/")
    s = config.load_settings()
    assert s.base_url == "https://my.ocl.org"
    assert s.api_path == "/api/v2"
    assert s.api_base == "https://my.ocl.org/api/v2"


def test_empty_api_path_means_root(monkeypatch):
    monkeypatch.setenv("OCL_BASE_URL", "https://my.ocl.org")
    monkeypatch.setenv("OCL_API_PATH", "")
    s = config.load_settings()
    assert s.api_path == ""
    assert s.api_base == "https://my.ocl.org"


def test_token_is_optional_but_honoured(monkeypatch):
    monkeypatch.setenv("OCL_TOKEN", "abc123")
    s = config.load_settings()
    assert s.uses_token is True
    assert s.token == "abc123"


def test_verify_ssl_false(monkeypatch):
    monkeypatch.setenv("OCL_VERIFY_SSL", "false")
    assert config.load_settings().verify_ssl is False


@pytest.mark.parametrize("value", ["0", "no", "off", "FALSE"])
def test_cache_disabled_variants(monkeypatch, value):
    monkeypatch.setenv("OCL_CACHE_ENABLED", value)
    assert config.load_settings().cache_enabled is False


def test_invalid_timeout_raises(monkeypatch):
    monkeypatch.setenv("OCL_REQUEST_TIMEOUT", "soon")
    with pytest.raises(OCLConfigError):
        config.load_settings()


def test_negative_retries_raises(monkeypatch):
    monkeypatch.setenv("OCL_MAX_RETRIES", "-1")
    with pytest.raises(OCLConfigError):
        config.load_settings()
