"""FHIR patient-compartment helpers for patient-level authorisation.

Two enforcement points use these:

* the request gate binds a FHIR search to the acting user's patients before
  it is issued (adding ``patient=`` / ``_id=`` when absent, rejecting
  out-of-scope values and unverifiable chained parameters);
* the response gate re-checks every returned resource's patient references,
  so anything the request side could not see coming (``_include``, a read of
  a non-Patient resource by id, a server that ignores a parameter) is still
  withheld.

Only the reference *shape* is trusted here; a reference that cannot be parsed
to a Patient id is treated as out of scope rather than ignored.
"""

from __future__ import annotations

from typing import Any

# Resource types whose instances belong to a patient compartment and support
# the ``patient`` search parameter (FHIR R5 CompartmentDefinition/patient,
# commonly used subset).
PATIENT_COMPARTMENT_TYPES = frozenset({
    "Account", "AdverseEvent", "AllergyIntolerance", "Appointment", "Basic",
    "CarePlan", "CareTeam", "ClinicalImpression", "Communication",
    "CommunicationRequest", "Composition", "Condition", "Consent", "Coverage",
    "DetectedIssue", "DeviceRequest", "DiagnosticReport", "DocumentReference",
    "Encounter", "EpisodeOfCare", "FamilyMemberHistory", "Flag", "Goal",
    "ImagingStudy", "Immunization", "List", "MedicationAdministration",
    "MedicationDispense", "MedicationRequest", "MedicationStatement",
    "NutritionOrder", "Observation", "Procedure", "QuestionnaireResponse",
    "RiskAssessment", "ServiceRequest", "Specimen",
})

# Fields that carry the owning patient on compartment resources.
_PATIENT_REF_FIELDS = ("subject", "patient", "beneficiary", "individual")

# Search parameters that name the patient. Anything else that starts with
# one of these stems (chains, modifiers other than :Patient) is unverifiable.
_PATIENT_PARAMS = ("patient", "subject", "patient:Patient", "subject:Patient")


def parse_patient_reference(reference: str) -> str | None:
    """Return the Patient id from 'Patient/x', '.../Patient/x/_history/2'
    or an absolute URL; None if the reference is not to a Patient."""
    if not isinstance(reference, str):
        return None
    parts = [p for p in reference.split("?")[0].split("/") if p]
    for i in range(len(parts) - 1):
        if parts[i] == "Patient":
            return parts[i + 1]
    return None


def patient_refs_in(node: Any) -> set[str]:
    """Every Patient referenced anywhere inside ``node``, however deep.

    Deliberately not a per-type field list: a patient can hang off Task.for,
    Group.member.entity, Appointment.participant.actor, Provenance.target or
    a nested Bundle entry, and a list that misses one leaks that record.
    """
    found: set[str] = set()
    if isinstance(node, dict):
        if node.get("resourceType") == "Patient" and node.get("id"):
            found.add(str(node["id"]))
        pid = parse_patient_reference(node.get("reference"))
        if pid:
            found.add(pid)
        for value in node.values():
            found |= patient_refs_in(value)
    elif isinstance(node, list):
        for item in node:
            found |= patient_refs_in(item)
    return found


def patient_ids_in(resource: dict[str, Any]) -> set[str] | None:
    """Patient ids a resource belongs to.

    Returns None when the resource carries no patient data at all (e.g. an
    Organization or a ValueSet), and a possibly-empty set otherwise. An empty
    set means "patient data, owner unknown", which callers treat as out of
    scope. A resource referencing several patients needs all of them in scope.
    """
    rtype = resource.get("resourceType")
    if rtype == "Patient":
        return {str(resource.get("id"))} if resource.get("id") else set()
    found = patient_refs_in(resource)
    has_owner_field = any(
        isinstance(ref, dict) and "reference" in ref
        for key in _PATIENT_REF_FIELDS
        for ref in (resource[key] if isinstance(resource.get(key), list)
                    else [resource.get(key)])
    )
    if found or rtype in PATIENT_COMPARTMENT_TYPES or has_owner_field:
        return found
    return None


def resource_in_scope(resource: dict[str, Any], allowed: frozenset[str]) -> bool:
    ids = patient_ids_in(resource)
    if ids is None:
        return True
    return bool(ids) and ids <= allowed


def split_ids(value: str) -> list[str]:
    """Split a FHIR search value list ('Patient/a,b') into bare ids."""
    out = []
    for item in str(value).split(","):
        item = item.strip()
        if not item:
            continue
        out.append(parse_patient_reference(item) or item)
    return out


def unverifiable_patient_params(params: dict[str, Any]) -> list[str]:
    """Parameters that name a patient indirectly (chains, _has, other
    modifiers) and so cannot be checked against the acting user's scope."""
    bad = []
    for key in params:
        stem = key.split(".")[0].split(":")[0]
        indirect = stem in ("patient", "subject") and key not in _PATIENT_PARAMS
        if key.startswith("_has") or indirect:
            bad.append(key)
    return bad


def patient_param_values(params: dict[str, Any]) -> list[str] | None:
    """All patient ids named by direct patient parameters, or None if none."""
    values: list[str] = []
    present = False
    for key in _PATIENT_PARAMS:
        if key in params:
            present = True
            values.extend(split_ids(params[key]))
    return values if present else None
