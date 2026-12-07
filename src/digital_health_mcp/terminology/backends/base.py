"""The contract every terminology backend implements.

The tool layer never talks to OCL or a FHIR server directly; it resolves a
code system to a backend (see :mod:`..registry`) and calls one of the
operations below. They mirror the FHIR terminology-service operations, so a
new server type is a new class, not new tools:

==============  =======================================
operation       FHIR equivalent
==============  =======================================
``search``      ``ValueSet/$expand?filter=``
``lookup``      ``CodeSystem/$lookup``
``validate``    ``CodeSystem/$validate-code``
``translate``   ``ConceptMap/$translate``
``relations``   ``$lookup`` parent / child properties
==============  =======================================

Every method returns plain dicts in the shapes produced by the OCL
summarisers in :mod:`..models`, so results look the same whichever server
answered.
"""

from __future__ import annotations

from typing import Any, Protocol

from ..systems import SystemRef

RELATIONSHIPS = ("all", "parents", "children")


class TerminologyBackend(Protocol):
    name: str
    kind: str

    def describe(self) -> dict[str, Any]: ...

    async def status(self, check: bool = True) -> dict[str, Any]: ...

    async def search(
        self, system: SystemRef, query: str, *, locale: str = "",
        include_retired: bool = False, limit: int = 25,
    ) -> dict[str, Any]: ...

    async def lookup(
        self, system: SystemRef, code: str, *, include_mappings: bool = False,
        include_versions: bool = False,
    ) -> dict[str, Any]: ...

    async def validate(
        self, system: SystemRef, code: str, display: str = "",
    ) -> dict[str, Any]: ...

    async def translate(
        self, system: SystemRef, code: str, target: SystemRef, limit: int = 25,
    ) -> list[dict[str, Any]]: ...

    async def relations(
        self, system: SystemRef, code: str, *, relationship: str = "all",
        map_type: str = "", direction: str = "from", limit: int = 50,
    ) -> dict[str, Any]: ...
