"""Code-system identifiers shared by the terminology backends.

FHIR names a code system by canonical URI (``http://snomed.info/sct``); OCL
names it by owner + source short code (``IHIMS/SNOMEDCT``). Tools accept
either form, plus the short aliases below, and :func:`parse_system` reduces
all of them to one :class:`SystemRef`.

The URI -> OCL source table is configurable with ``INTEROP_CODE_SYSTEMS``
(JSON object of ``{"<uri>": "<SOURCE>" | "<OWNER>/<SOURCE>"}``). The default
source short codes must be confirmed against the target OCL deployment.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass

SNOMED_CT = "http://snomed.info/sct"
ICD11_MMS = "http://id.who.int/icd/release/11/mms"
LOINC = "http://loinc.org"

DEFAULT_CODE_SYSTEMS: dict[str, str] = {
    SNOMED_CT: "SNOMEDCT",
    ICD11_MMS: "ICD11",
    LOINC: "LOINC",
}

# Case-insensitive shorthands accepted wherever a system is expected.
ALIASES: dict[str, str] = {
    "SNOMED": SNOMED_CT,
    "SNOMEDCT": SNOMED_CT,
    "SNOMED-CT": SNOMED_CT,
    "SCT": SNOMED_CT,
    "ICD11": ICD11_MMS,
    "ICD-11": ICD11_MMS,
    "ICD11MMS": ICD11_MMS,
    "LOINC": LOINC,
}


def code_system_map() -> dict[str, str]:
    raw = os.environ.get("INTEROP_CODE_SYSTEMS", "").strip()
    table = dict(DEFAULT_CODE_SYSTEMS)
    if raw:
        table.update(json.loads(raw))
    return table


@dataclass(frozen=True)
class SystemRef:
    """One code system, as every backend needs to see it.

    ``uri`` is the canonical URI when known; ``ocl_owner`` / ``ocl_source``
    locate the same system on OCL (owner may be empty and discovered later).
    """

    raw: str
    uri: str | None = None
    ocl_owner: str = ""
    ocl_source: str = ""

    @property
    def label(self) -> str:
        return self.uri or (
            f"{self.ocl_owner}/{self.ocl_source}" if self.ocl_owner else self.ocl_source
        ) or "any"


def parse_system(system: str, table: dict[str, str] | None = None) -> SystemRef:
    """Normalise a URI, alias, ``OWNER/SOURCE`` or bare OCL source code."""
    table = code_system_map() if table is None else table
    value = (system or "").strip()
    if not value:
        return SystemRef(raw="")
    if "://" in value:
        uri = value.rstrip("/")
        owner, source = _split_spec(table.get(uri, ""))
        return SystemRef(raw=value, uri=uri, ocl_owner=owner, ocl_source=source)
    if "/" in value:
        owner, source = _split_spec(value)
        uri = next((u for u, s in table.items() if _split_spec(s)[1] == source), None)
        return SystemRef(raw=value, uri=uri, ocl_owner=owner, ocl_source=source)
    uri = ALIASES.get(value.upper().replace(" ", ""))
    if uri is None:
        uri = next((u for u, s in table.items() if _split_spec(s)[1] == value), None)
    if uri is not None:
        owner, source = _split_spec(table.get(uri, value))
        return SystemRef(raw=value, uri=uri, ocl_owner=owner, ocl_source=source)
    return SystemRef(raw=value, ocl_source=value)


def _split_spec(spec: str) -> tuple[str, str]:
    if not spec:
        return "", ""
    if "/" in spec:
        owner, source = spec.split("/", 1)
        return owner, source
    return "", spec
