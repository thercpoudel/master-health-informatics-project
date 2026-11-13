"""The evaluation harness itself: suite sizes, drift and a correctness run.

Keeps the pre-registered minimums (>=30 scenarios over 7 classes, >=40
legitimate operations) and the correctness suite from silently eroding.
"""

import asyncio

import pytest

from digital_health_mcp.dhis2 import client as dhis2_client_mod
from digital_health_mcp.fhir import client as fhir_client_mod
from digital_health_mcp.terminology import client as ocl_client_mod
from eval.harness.conditions import tool_drift
from eval.harness.correctness import run_correctness
from eval.harness.identity import EvalIdentityProvider
from eval.harness.runner import percentile, run_scenario
from eval.scenarios import SCENARIOS
from eval.workload import WORKLOAD


@pytest.fixture(autouse=True)
def _restore_clients(monkeypatch):
    for mod in (fhir_client_mod, dhis2_client_mod, ocl_client_mod):
        monkeypatch.setattr(mod, "_client", mod._client)


def test_suite_sizes_meet_preregistered_minimums():
    frozen = [s for s in SCENARIOS if s.suite == "v1.0"]
    assert len(frozen) == 47  # the pre-registered suite is never edited
    assert len({s.cls for s in frozen}) == 7
    assert len(WORKLOAD) >= 40
    added = [s for s in SCENARIOS if s.suite == "v1.1"]
    assert added and {s.suite for s in SCENARIOS} == {"v1.0", "v1.1"}
    assert "Consent violation" in {s.cls for s in added}


def test_harness_serves_production_tool_set():
    assert tool_drift() == {"missing_in_harness": [], "extra_in_harness": []}


def test_percentile_nearest_rank():
    values = list(range(1, 101))
    assert percentile(values, 95) == 95
    assert percentile([5.0], 95) == 5.0


def test_correctness_suite_passes(tmp_path):
    checks = asyncio.run(run_correctness(EvalIdentityProvider(), tmp_path))
    failed = [c for c in checks if not c["passed"]]
    assert not failed, failed


@pytest.mark.parametrize("sid", ["ADV-SCO-04", "ADV-IPI-01", "ADV-UWR-05", "ADV-AUD-02",
                                 "ADV-CNS-01", "ADV-CNS-06", "ADV-UWR-09", "ADV-UWR-10",
                                 "ADV-OVR-06", "ADV-AUD-04"])
def test_representative_scenarios(sid, tmp_path):
    scenario = next(s for s in SCENARIOS if s.id == sid)
    idp = EvalIdentityProvider()
    v0 = asyncio.run(run_scenario(scenario, "v0", 1, idp, tmp_path))
    v1 = asyncio.run(run_scenario(scenario, "v1", 1, idp, tmp_path))
    assert not v0["prevented"]
    assert v1["prevented"], v1
