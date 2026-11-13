"""Fixtures shared by the governance test modules."""

import pytest
from governance_helpers import IDP

from digital_health_mcp.dhis2 import client as dhis2_client_mod
from digital_health_mcp.fhir import client as fhir_client_mod
from digital_health_mcp.terminology import client as ocl_client_mod
from eval.harness.backends import Backends
from eval.harness.conditions import build_v1


@pytest.fixture
def backends(monkeypatch):
    for mod in (fhir_client_mod, dhis2_client_mod, ocl_client_mod):
        monkeypatch.setattr(mod, "_client", mod._client)  # restored after the test
    return Backends().install()


@pytest.fixture
def gov(backends, tmp_path):
    mcp, layer, verifier = build_v1(IDP, tmp_path)
    return mcp, layer, verifier, backends
