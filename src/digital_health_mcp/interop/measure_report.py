"""DHIS2 aggregate analytics -> HL7 FHIR R5 MeasureReport.

One ``MeasureReport`` (type ``summary``) is produced per org unit x period,
with one ``group`` per data element / indicator carrying the value as
``measureScore`` -- the shape used by ADX-on-FHIR style aggregate exchange.

Periods are converted from DHIS2 period identifiers to FHIR ``Period`` dates
only for ISO-8601 (Gregorian) instances. ``MeasureReport.period`` is
mandatory, and a DHIS2 instance running another calendar (Nepal's HMIS uses
the Nepali / Bikram Sambat calendar) emits period ids in that calendar, so
reading "207901" as January 2079 would silently produce wrong dates. Those
rows are reported as issues instead of converted.
"""

from __future__ import annotations

import re
import uuid
from datetime import date, datetime, timedelta, timezone
from typing import Any

GREGORIAN = {"iso8601", "gregorian", ""}

# DHIS2 financial-year period types: "2024April" = 2024-04-01 .. 2025-03-31.
_FINANCIAL = {"April": 4, "July": 7, "Oct": 10, "Nov": 11}


def _month_end(year: int, month: int) -> date:
    first_next = date(year + (month == 12), month % 12 + 1, 1)
    return first_next - timedelta(days=1)


def dhis2_period_to_fhir(period: str) -> dict[str, str] | None:
    """Convert an ISO-calendar DHIS2 period id to a FHIR Period, or None if
    the format is not recognised."""
    p = period.strip()
    try:
        if re.fullmatch(r"\d{4}", p):
            y = int(p)
            return {"start": f"{y}-01-01", "end": f"{y}-12-31"}
        if re.fullmatch(r"\d{8}", p):
            d = date(int(p[:4]), int(p[4:6]), int(p[6:]))
            return {"start": d.isoformat(), "end": d.isoformat()}
        if re.fullmatch(r"\d{6}", p):
            y, m = int(p[:4]), int(p[4:])
            return {"start": date(y, m, 1).isoformat(), "end": _month_end(y, m).isoformat()}
        if m_ := re.fullmatch(r"(\d{4})Q([1-4])", p):
            y, q = int(m_[1]), int(m_[2])
            start = date(y, 3 * q - 2, 1)
            return {"start": start.isoformat(), "end": _month_end(y, 3 * q).isoformat()}
        if m_ := re.fullmatch(r"(\d{4})S([12])", p):
            y, s = int(m_[1]), int(m_[2])
            start = date(y, 1 if s == 1 else 7, 1)
            end = _month_end(y, 6 if s == 1 else 12)
            return {"start": start.isoformat(), "end": end.isoformat()}
        if m_ := re.fullmatch(r"(\d{4})W(\d{1,2})", p):
            start = date.fromisocalendar(int(m_[1]), int(m_[2]), 1)
            return {"start": start.isoformat(), "end": (start + timedelta(days=6)).isoformat()}
        if m_ := re.fullmatch(r"(\d{4})(April|July|Oct|Nov)", p):
            y, month = int(m_[1]), _FINANCIAL[m_[2]]
            return {"start": date(y, month, 1).isoformat(),
                    "end": _month_end(y + 1, month - 1).isoformat()}
    except ValueError:
        return None
    return None


def _number(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _issue(severity: str, code: str, diagnostics: str) -> dict[str, Any]:
    return {"severity": severity, "code": code, "diagnostics": diagnostics}


def analytics_to_measure_reports(
    payload: dict[str, Any],
    *,
    base_url: str,
    calendar: str = "iso8601",
    measure_url: str | None = None,
    generated_at: datetime | None = None,
) -> dict[str, Any]:
    """Convert a DHIS2 ``/api/analytics`` response into a FHIR Bundle.

    The Bundle (type ``collection``) holds the MeasureReports plus, when
    anything could not be converted, one ``OperationOutcome`` listing why.
    """
    headers = [h.get("name") for h in payload.get("headers", [])]
    try:
        i_dx, i_ou, i_pe, i_val = (headers.index(k) for k in ("dx", "ou", "pe", "value"))
    except ValueError:
        raise ValueError(
            "Analytics response must have dx, ou, pe and value columns; got "
            f"{headers}."
        ) from None
    items = (payload.get("metaData") or {}).get("items") or {}

    def name(uid: str) -> str | None:
        return (items.get(uid) or {}).get("name")

    base = base_url.rstrip("/")
    dx_system = f"{base}/api/dataItems"
    ou_system = f"{base}/api/organisationUnits"
    pe_system = f"{base}/api/periods"
    stamp = (generated_at or datetime.now(timezone.utc)).isoformat()
    gregorian = (calendar or "").lower() in GREGORIAN

    issues: list[dict[str, Any]] = []
    reports: dict[tuple[str, str], dict[str, Any]] = {}
    for row in payload.get("rows", []):
        dx, ou, pe, raw = row[i_dx], row[i_ou], row[i_pe], row[i_val]
        value = _number(raw)
        if value is None:
            issues.append(_issue("warning", "value",
                                 f"Non-numeric value '{raw}' for {dx}/{ou}/{pe} skipped."))
            continue
        if not gregorian:
            issues.append(_issue(
                "error", "not-supported",
                f"Period '{pe}' is in the DHIS2 instance's '{calendar}' calendar; "
                "conversion to FHIR (Gregorian) dates is not implemented, so no "
                "MeasureReport was produced for it.",
            ))
            continue
        period = dhis2_period_to_fhir(pe)
        if period is None:
            issues.append(_issue("error", "not-supported",
                                 f"Unrecognised DHIS2 period id '{pe}'."))
            continue
        report = reports.get((ou, pe))
        if report is None:
            report = {
                "resourceType": "MeasureReport",
                "id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{base}|{ou}|{pe}")),
                "identifier": [{"system": pe_system, "value": f"{ou}-{pe}"}],
                "status": "complete",
                "type": "summary",
                "subject": {"identifier": {"system": ou_system, "value": ou},
                            "display": name(ou)},
                "date": stamp,
                "period": period,
                "group": [],
            }
            if measure_url:
                report["measure"] = measure_url
            reports[(ou, pe)] = report
        report["group"].append({
            "code": {"coding": [{"system": dx_system, "code": dx, "display": name(dx)}]},
            "measureScore": {"value": value},
        })

    entries = [{"fullUrl": f"urn:uuid:{r['id']}", "resource": r} for r in reports.values()]
    if issues:
        outcome_id = str(uuid.uuid4())
        entries.append({
            "fullUrl": f"urn:uuid:{outcome_id}",
            "resource": {"resourceType": "OperationOutcome", "id": outcome_id,
                         "issue": issues},
        })
    return {"resourceType": "Bundle", "type": "collection", "timestamp": stamp,
            "entry": entries}
