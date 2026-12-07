"""Route each code system to the terminology server that serves it.

OCL is always registered and is the default route, so with no configuration
the connector behaves exactly as before. Further servers are added through
``TERMINOLOGY_SERVERS``, a JSON object keyed by server name::

    {
      "snowstorm": {
        "type": "fhir",
        "base_url": "https://snowstorm.example.org/fhir",
        "systems": ["http://snomed.info/sct"]
      },
      "who-icd": {
        "type": "fhir",
        "base_url": "https://id.who.int/fhir",
        "systems": ["http://id.who.int/icd/release/11/mms"],
        "headers": {"API-Version": "v2", "Accept-Language": "en"},
        "auth": {
          "type": "client_credentials",
          "token_url": "https://icdaccessmanagement.who.int/connect/token",
          "scope": "icdapi_access",
          "client_id_env": "ICD_API_CLIENT_ID",
          "client_secret_env": "ICD_API_CLIENT_SECRET"
        }
      }
    }

Routing rules, applied to the ``system`` argument of every tool:

1. ``OWNER/SOURCE`` (e.g. ``IHIMS/SNOMEDCT``) always goes to OCL, so the
   Nepal-published copy of a standard stays reachable after it is routed
   elsewhere;
2. a URI or alias (``http://snomed.info/sct``, ``SNOMEDCT``, ``ICD-11``)
   goes to the server that lists it under ``systems``;
3. everything else goes to OCL.
"""

from __future__ import annotations

import json
import os
from typing import Any

from .backends.base import TerminologyBackend
from .backends.fhir import FHIRServerConfig, FHIRTerminologyBackend
from .backends.ocl import OCLBackend
from .exceptions import OCLConfigError
from .systems import SystemRef, code_system_map, parse_system


class TerminologyRegistry:
    def __init__(
        self,
        ocl: OCLBackend | None = None,
        servers: list[TerminologyBackend] | None = None,
        table: dict[str, str] | None = None,
    ) -> None:
        self.ocl = ocl or OCLBackend()
        self.servers = list(servers or [])
        self.table = table
        self.routes: dict[str, TerminologyBackend] = {}
        for server in self.servers:
            for uri in getattr(server, "config").systems:
                if uri in self.routes:
                    raise OCLConfigError(
                        f"Code system {uri} is claimed by both "
                        f"'{self.routes[uri].name}' and '{server.name}'."
                    )
                self.routes[uri] = server

    @property
    def backends(self) -> list[TerminologyBackend]:
        return [self.ocl, *self.servers]

    def parse(self, system: str) -> SystemRef:
        return parse_system(system, self.table if self.table is not None else code_system_map())

    def resolve(self, system: str) -> tuple[TerminologyBackend, SystemRef]:
        ref = self.parse(system)
        explicit_ocl = "/" in ref.raw and "://" not in ref.raw
        if not explicit_ocl and ref.uri and ref.uri in self.routes:
            return self.routes[ref.uri], ref
        return self.ocl, ref

    def describe(self) -> dict[str, Any]:
        return {
            "default": self.ocl.name,
            "routes": {uri: b.name for uri, b in self.routes.items()},
            "servers": [b.describe() for b in self.backends],
        }


def load_servers(raw: str | None = None) -> list[TerminologyBackend]:
    raw = os.environ.get("TERMINOLOGY_SERVERS", "") if raw is None else raw
    if not raw.strip():
        return []
    try:
        spec = json.loads(raw)
    except ValueError as exc:
        raise OCLConfigError(f"TERMINOLOGY_SERVERS is not valid JSON: {exc}") from exc
    if not isinstance(spec, dict):
        raise OCLConfigError("TERMINOLOGY_SERVERS must be a JSON object keyed by server name.")
    servers: list[TerminologyBackend] = []
    for name, cfg in spec.items():
        kind = str((cfg or {}).get("type", "fhir")).lower()
        if kind != "fhir":
            raise OCLConfigError(f"Terminology server '{name}': unsupported type '{kind}'.")
        servers.append(FHIRTerminologyBackend(FHIRServerConfig.from_dict(name, cfg)))
    return servers


# ---------------------------------------------------------------------- #
# Lazy singleton, mirroring client.get_client().
# ---------------------------------------------------------------------- #
_registry: TerminologyRegistry | None = None


def get_registry() -> TerminologyRegistry:
    global _registry
    if _registry is None:
        _registry = TerminologyRegistry(servers=load_servers())
    return _registry


def set_registry(registry: TerminologyRegistry | None) -> None:
    """Install (or with ``None``, drop) the registry; used by tests and eval."""
    global _registry
    _registry = registry
