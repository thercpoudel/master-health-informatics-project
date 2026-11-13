"""Interoperability flows: DHIS2 -> FHIR MeasureReport, FHIR codings -> OCL."""

import asyncio
import json

import pytest

from digital_health_mcp.dhis2 import client as dhis2_client_mod
from digital_health_mcp.fhir import client as fhir_client_mod
from digital_health_mcp.interop.codings import (
    code_system_map,
    extract_codings,
    to_operation_outcome,
    validate_resource_codings,
)
from digital_health_mcp.interop.measure_report import (
    analytics_to_measure_reports,
    dhis2_period_to_fhir,
)
from digital_health_mcp.terminology import client as ocl_client_mod
from eval.harness.backends import Backends
from eval.harness.conditions import build_v0, call

PAYLOAD = {
    "headers": [{"name": "dx"}, {"name": "pe"}, {"name": "ou"}, {"name": "value"}],
    "rows": [["DE1", "202401", "OU1", "12"], ["DE2", "202401", "OU1", "3.5"],
             ["DE1", "202402", "OU1", "n/a"]],
    "metaData": {"items": {"DE1": {"name": "ANC 1"}, "OU1": {"name": "Morang"}}},
}


@pytest.fixture
def backends(monkeypatch):
    for mod in (fhir_client_mod, dhis2_client_mod, ocl_client_mod):
        monkeypatch.setattr(mod, "_client", mod._client)  # restored after the test
    return Backends().install()


@pytest.mark.parametrize("period, start, end", [
    ("2024", "2024-01-01", "2024-12-31"),
    ("202402", "2024-02-01", "2024-02-29"),
    ("2023Q4", "2023-10-01", "2023-12-31"),
    ("2026W1", "2025-12-29", "2026-01-04"),
    ("2026S1", "2026-01-01", "2026-06-30"),
    ("2025July", "2025-07-01", "2026-06-30"),
    ("20260301", "2026-03-01", "2026-03-01"),
])
def test_period_conversion(period, start, end):
    assert dhis2_period_to_fhir(period) == {"start": start, "end": end}


@pytest.mark.parametrize("period", ["2024BiW1", "202413", "LAST_12_MONTHS", "2024W60"])
def test_unrecognised_periods_return_none(period):
    assert dhis2_period_to_fhir(period) is None


def test_measure_report_shape():
    bundle = analytics_to_measure_reports(PAYLOAD, base_url="https://d.example/",
                                          measure_url="https://m.example/Measure/anc")
    reports = [e["resource"] for e in bundle["entry"]
               if e["resource"]["resourceType"] == "MeasureReport"]
    assert len(reports) == 1
    r = reports[0]
    assert r["status"] == "complete" and r["type"] == "summary"
    assert r["measure"] == "https://m.example/Measure/anc"
    assert r["period"] == {"start": "2024-01-01", "end": "2024-01-31"}
    assert r["subject"]["identifier"] == {
        "system": "https://d.example/api/organisationUnits", "value": "OU1"}
    assert [g["measureScore"]["value"] for g in r["group"]] == [12.0, 3.5]
    assert r["group"][0]["code"]["coding"][0]["display"] == "ANC 1"
    outcome = bundle["entry"][-1]["resource"]
    assert outcome["resourceType"] == "OperationOutcome"
    assert "Non-numeric" in outcome["issue"][0]["diagnostics"]


def test_measure_report_ids_are_stable():
    a = analytics_to_measure_reports(PAYLOAD, base_url="https://d.example")
    b = analytics_to_measure_reports(PAYLOAD, base_url="https://d.example")
    assert a["entry"][0]["resource"]["id"] == b["entry"][0]["resource"]["id"]


def test_non_gregorian_calendar_is_refused_not_guessed():
    bundle = analytics_to_measure_reports(PAYLOAD, base_url="x", calendar="nepali")
    kinds = [e["resource"]["resourceType"] for e in bundle["entry"]]
    assert kinds == ["OperationOutcome"]


def test_missing_columns_raise():
    with pytest.raises(ValueError):
        analytics_to_measure_reports({"headers": [{"name": "dx"}], "rows": []}, base_url="x")


def test_extract_codings_finds_nested_paths():
    resource = {"resourceType": "Observation",
                "code": {"coding": [{"system": "s", "code": "1"}]},
                "component": [{"code": {"coding": [{"system": "s", "code": "2"}]}}]}
    found = extract_codings(resource)
    assert [c["expression"] for c in found] == [
        "Observation.code.coding[0]", "Observation.component[0].code.coding[0]"]


def test_code_system_map_override(monkeypatch):
    monkeypatch.setenv("INTEROP_CODE_SYSTEMS", json.dumps({"http://loinc.org": "ORG/LNC"}))
    assert code_system_map()["http://loinc.org"] == "ORG/LNC"


def test_empty_resource_outcome_is_informational():
    assert to_operation_outcome([])["issue"][0]["severity"] == "information"


def test_validate_codings_against_ocl(backends):
    condition = {"resourceType": "Condition", "code": {"coding": [
        {"system": "http://snomed.info/sct", "code": "44054006"},
        {"system": "http://snomed.info/sct", "code": "00000"}]}}
    report = asyncio.run(validate_resource_codings(
        condition, ocl_client_mod.get_client(),
        target_system="http://id.who.int/icd/release/11/mms"))
    assert report["summary"] == {"valid": 1, "invalid-code": 1}
    assert report["codings"][0]["translations"][0]["code"] == "5A11"
    assert report["operationOutcome"]["issue"][1]["severity"] == "error"


def test_interop_tools_registered_and_working(backends):
    mcp = build_v0()
    res = asyncio.run(call(mcp, "dhis2_analytics_to_fhir", {
        "data_dimension": "ANCVISIT001", "org_units": "MORANG00001", "periods": "2026Q1"}))
    bundle = json.loads(res.text)
    assert bundle["entry"][0]["resource"]["period"] == {"start": "2026-01-01",
                                                        "end": "2026-03-31"}
    res = asyncio.run(call(mcp, "fhir_check_codings", {"resource": {
        "resourceType": "Condition",
        "code": {"coding": [{"system": "http://snomed.info/sct", "code": "38341003",
                             "display": "Hypertensive disorder"}]}}}))
    assert json.loads(res.text)["summary"] == {"valid": 1}
