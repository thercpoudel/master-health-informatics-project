"""Generic HL7 FHIR terminology-service backend.

Talks to any server implementing the standard FHIR terminology operations,
which covers the common SNOMED CT servers (Snowstorm, Ontoserver), public
test servers (tx.fhir.org) and the WHO ICD-API FHIR endpoint for ICD-11. A
server is added through configuration only (see :mod:`..registry`); there is
no server-specific code here.

Security notes:

* requests go only to the configured ``base_url``; tool arguments are sent as
  query parameters, never interpolated into the path;
* credentials are read from the environment variables the config names, so
  secrets never appear in ``TERMINOLOGY_SERVERS`` itself;
* the client is read-only (GET only).
"""

from __future__ import annotations

import asyncio
import os
import time
from dataclasses import dataclass, field
from typing import Any

import httpx

from ..exceptions import (
    OCLAPIError,
    OCLAuthError,
    OCLConfigError,
    OCLConnectionError,
    OCLNotFoundError,
    TerminologyServerError,
)
from ..systems import SystemRef

_RETRYABLE_STATUS = frozenset({502, 503, 504})
# $translate relationships that do not express a usable translation.
_NOT_TRANSLATIONS = {"UNMATCHED", "DISJOINT", "NOT-RELATED-TO"}


@dataclass(frozen=True)
class FHIRServerConfig:
    name: str
    base_url: str
    systems: tuple[str, ...]
    auth: dict[str, Any] = field(default_factory=dict)
    headers: dict[str, str] = field(default_factory=dict)
    valuesets: dict[str, str] = field(default_factory=dict)
    conceptmaps: dict[str, str] = field(default_factory=dict)
    fhir_version: str = "R4"
    timeout: float = 30.0
    max_retries: int = 2
    verify_ssl: bool = True

    @classmethod
    def from_dict(cls, name: str, raw: dict[str, Any]) -> FHIRServerConfig:
        base = str(raw.get("base_url") or raw.get("url") or "").strip().rstrip("/")
        if not base.startswith(("http://", "https://")):
            raise OCLConfigError(f"Terminology server '{name}' needs an http(s) base_url.")
        systems = tuple(str(s).rstrip("/") for s in raw.get("systems") or ())
        if not systems:
            raise OCLConfigError(
                f"Terminology server '{name}' must list the code-system URIs it serves."
            )
        version = str(raw.get("fhir_version", "R4")).upper()
        if version not in ("R4", "R5"):
            raise OCLConfigError(f"Terminology server '{name}': fhir_version must be R4 or R5.")
        return cls(
            name=name,
            base_url=base,
            systems=systems,
            auth=dict(raw.get("auth") or {}),
            headers={str(k): str(v) for k, v in (raw.get("headers") or {}).items()},
            valuesets=dict(raw.get("valuesets") or {}),
            conceptmaps=dict(raw.get("conceptmaps") or {}),
            fhir_version=version,
            timeout=float(raw.get("timeout", 30.0)),
            max_retries=int(raw.get("max_retries", 2)),
            verify_ssl=bool(raw.get("verify_ssl", True)),
        )


def _check_code(code: str) -> str:
    value = (code or "").strip()
    if not value or len(value) > 256 or any(ord(ch) < 32 for ch in value):
        raise OCLAPIError(400, f"Invalid code '{code}'.")
    return value


def _value(part: dict[str, Any]) -> Any:
    return next((v for k, v in part.items() if k.startswith("value")), None)


def _parameters(resource: Any) -> list[dict[str, Any]]:
    if not isinstance(resource, dict) or resource.get("resourceType") != "Parameters":
        return []
    return list(resource.get("parameter") or [])


def _first(params: list[dict[str, Any]], name: str) -> Any:
    return next((_value(p) for p in params if p.get("name") == name), None)


def _parts(param: dict[str, Any]) -> dict[str, Any]:
    return {p.get("name"): (_value(p) if any(k.startswith("value") for k in p) else p)
            for p in param.get("part") or []}


class FHIRTerminologyBackend:
    kind = "fhir"

    def __init__(
        self, config: FHIRServerConfig, transport: httpx.AsyncBaseTransport | None = None
    ) -> None:
        self.config = config
        self.name = config.name
        self._transport = transport
        self._client: httpx.AsyncClient | None = None
        self._lock = asyncio.Lock()
        self._token: tuple[str, float] | None = None

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "type": self.kind, "base_url": self.config.base_url,
                "systems": list(self.config.systems), "fhir_version": self.config.fhir_version}

    # ------------------------------------------------------------------ #
    # HTTP
    # ------------------------------------------------------------------ #
    async def _http(self) -> httpx.AsyncClient:
        if self._client is None:
            async with self._lock:
                if self._client is None:
                    self._client = httpx.AsyncClient(
                        base_url=self.config.base_url,
                        headers={"Accept": "application/fhir+json", **self.config.headers},
                        timeout=self.config.timeout,
                        verify=self.config.verify_ssl,
                        transport=self._transport,
                    )
        return self._client

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    async def _auth_header(self, client: httpx.AsyncClient) -> dict[str, str]:
        auth = self.config.auth
        kind = str(auth.get("type", "none")).lower()
        if kind == "none":
            return {}
        if kind == "bearer":
            token = os.environ.get(str(auth.get("token_env", "")), "").strip()
            if not token:
                raise OCLAuthError(f"{self.name}: env var {auth.get('token_env')} is empty.")
            return {"Authorization": f"Bearer {token}"}
        if kind != "client_credentials":
            raise OCLConfigError(f"{self.name}: unknown auth type '{kind}'.")
        if self._token and self._token[1] > time.monotonic():
            return {"Authorization": f"Bearer {self._token[0]}"}
        client_id = os.environ.get(str(auth.get("client_id_env", "")), "").strip()
        secret = os.environ.get(str(auth.get("client_secret_env", "")), "").strip()
        if not client_id or not secret:
            raise OCLAuthError(
                f"{self.name}: set {auth.get('client_id_env')} and "
                f"{auth.get('client_secret_env')} for OAuth client credentials."
            )
        try:
            response = await client.post(
                str(auth["token_url"]),
                data={"grant_type": "client_credentials", "scope": auth.get("scope", "")},
                auth=(client_id, secret),
            )
        except httpx.RequestError as exc:
            raise OCLConnectionError(f"{self.name}: token request failed: {exc}") from exc
        if response.status_code >= 400:
            raise OCLAuthError(f"{self.name}: token request returned {response.status_code}.")
        body = response.json()
        lifetime = float(body.get("expires_in", 3600))
        self._token = (body["access_token"], time.monotonic() + max(lifetime - 30, 0))
        return {"Authorization": f"Bearer {self._token[0]}"}

    async def get(self, path: str, params: list[tuple[str, str]] | dict[str, Any]) -> Any:
        client = await self._http()
        headers = await self._auth_header(client)
        for attempt in range(self.config.max_retries + 1):
            try:
                response = await client.get(path, params=params, headers=headers)
            except httpx.RequestError as exc:
                if attempt < self.config.max_retries:
                    await asyncio.sleep(min(0.5 * 2**attempt, 4.0))
                    continue
                raise OCLConnectionError(
                    f"Could not reach {self.name} at {self.config.base_url}: {exc}"
                ) from exc
            if response.status_code in _RETRYABLE_STATUS and attempt < self.config.max_retries:
                await asyncio.sleep(min(0.5 * 2**attempt, 4.0))
                continue
            break
        code = response.status_code
        if code in (401, 403):
            self._token = None
            raise OCLAuthError(f"{self.name}: authentication failed ({code}).")
        if code == 404:
            raise OCLNotFoundError(f"{self.name}: not found (404).")
        try:
            body = response.json()
        except ValueError:
            body = None
        if code >= 400:
            raise TerminologyServerError(self.name, code, _outcome_text(body, response))
        return body

    @staticmethod
    def _require_uri(system: SystemRef) -> str:
        if not system.uri:
            raise OCLAPIError(400, f"'{system.raw}' is not a code-system URI.")
        return system.uri

    # ------------------------------------------------------------------ #
    # Operations
    # ------------------------------------------------------------------ #
    async def status(self, check: bool = True) -> dict[str, Any]:
        out = {**self.describe(), "auth": self.config.auth.get("type", "none")}
        if not check:
            return out
        try:
            meta = await self.get("metadata", {"_summary": "true"})
        except (OCLAPIError, OCLConnectionError, OCLAuthError, OCLNotFoundError) as exc:
            out["status"] = f"Connection FAILED: {exc}"
            return out
        meta = meta or {}
        out.update({
            "status": "Connection OK",
            "software": (meta.get("software") or {}).get("name"),
            "software_version": (meta.get("software") or {}).get("version"),
            "server_fhir_version": meta.get("fhirVersion"),
        })
        return out

    async def search(
        self, system: SystemRef, query: str, *, locale: str = "",
        include_retired: bool = False, limit: int = 25,
    ) -> dict[str, Any]:
        uri = self._require_uri(system)
        params: dict[str, Any] = {
            "url": self.config.valuesets.get(uri, f"{uri}?fhir_vs"),
            "filter": query,
            "count": limit,
        }
        if locale:
            params["displayLanguage"] = locale
        if not include_retired:
            params["activeOnly"] = "true"
        vs = await self.get("ValueSet/$expand", params) or {}
        expansion = vs.get("expansion") or {}
        contains = (expansion.get("contains") or [])[:limit]
        return {
            "total_found": expansion.get("total"),
            "returned": len(contains),
            "concepts": [
                {"id": c.get("code"), "display_name": c.get("display"),
                 "system": c.get("system") or uri, "source": self.name,
                 "retired": bool(c.get("inactive")), "url": None}
                for c in contains
            ],
        }

    async def _lookup_params(
        self, uri: str, code: str, properties: tuple[str, ...] = ()
    ) -> list[dict[str, Any]]:
        params: list[tuple[str, str]] = [("system", uri), ("code", _check_code(code))]
        params += [("property", p) for p in properties]
        return _parameters(await self.get("CodeSystem/$lookup", params))

    async def lookup(
        self, system: SystemRef, code: str, *, include_mappings: bool = False,
        include_versions: bool = False,
    ) -> dict[str, Any]:
        uri = self._require_uri(system)
        params = await self._lookup_params(uri, code)
        names, properties = [], {}
        for p in params:
            if p.get("name") == "designation":
                parts = _parts(p)
                use = parts.get("use") or {}
                names.append({"name": parts.get("value"), "locale": parts.get("language"),
                              "name_type": use.get("display") or use.get("code")})
            elif p.get("name") == "property":
                parts = _parts(p)
                properties.setdefault(str(parts.get("code")), []).append(parts.get("value"))
        inactive = properties.get("inactive", [False])[0]
        definition = properties.get("definition", [None])[0]
        out = {
            "id": code,
            "display_name": _first(params, "display"),
            "system": uri,
            "source": _first(params, "name") or self.name,
            "version": _first(params, "version"),
            "retired": bool(inactive),
            "names": names,
            "descriptions": [{"description": definition}] if definition else [],
            "properties": properties,
            "server": self.name,
        }
        if include_mappings:
            out["mappings_note"] = (
                "FHIR $lookup does not return mappings; use terminology_translate "
                "with a target system."
            )
        if include_versions:
            out["versions_note"] = "Concept version history is not exposed by FHIR $lookup."
        return out

    async def validate(
        self, system: SystemRef, code: str, display: str = "",
    ) -> dict[str, Any]:
        uri = self._require_uri(system)

        async def run(with_display: bool) -> list[dict[str, Any]]:
            params = {"url": uri, "code": _check_code(code)}
            if with_display:
                params["display"] = display
            return _parameters(await self.get("CodeSystem/$validate-code", params))

        params = await run(bool(display))
        result = bool(_first(params, "result"))
        status = "valid" if result else "invalid-code"
        if not result and display and bool(_first(await run(False), "result")):
            status = "display-mismatch"
        if result and _first(params, "inactive"):
            status = "retired"
        return {
            "valid": status != "invalid-code",
            "status": status,
            "system": uri,
            "code": code,
            "display_name": _first(params, "display"),
            "retired": status == "retired",
            "message": _first(params, "message"),
            "server": self.name,
        }

    async def translate(
        self, system: SystemRef, code: str, target: SystemRef, limit: int = 25,
    ) -> list[dict[str, Any]]:
        uri = self._require_uri(system)
        r5 = self.config.fhir_version == "R5"
        params: dict[str, Any] = {"system": uri, ("sourceCode" if r5 else "code"): _check_code(code)}
        if target.uri:
            params["targetSystem" if r5 else "targetsystem"] = target.uri
            if target.uri in self.config.conceptmaps:
                params["url"] = self.config.conceptmaps[target.uri]
        out = []
        for p in _parameters(await self.get("ConceptMap/$translate", params)):
            if p.get("name") != "match":
                continue
            parts = _parts(p)
            relation = str(parts.get("relationship") or parts.get("equivalence") or "").upper()
            coding = parts.get("concept") or {}
            if relation in _NOT_TRANSLATIONS or not coding.get("code"):
                continue
            out.append({
                "map_type": relation or "EQUIVALENT",
                "from_source": uri,
                "from_concept_code": code,
                "to_source": coding.get("system"),
                "to_concept_code": coding.get("code"),
                "to_concept_name": coding.get("display"),
                "to_system": coding.get("system"),
                "url": parts.get("source") or parts.get("originMap"),
                "server": self.name,
            })
        return out[:limit]

    async def relations(
        self, system: SystemRef, code: str, *, relationship: str = "all",
        map_type: str = "", direction: str = "from", limit: int = 50,
    ) -> dict[str, Any]:
        uri = self._require_uri(system)
        wanted = {"parents": ("parent",), "children": ("child",)}.get(
            relationship, ("parent", "child"))
        params = await self._lookup_params(uri, code, wanted)
        found: dict[str, list[dict[str, Any]]] = {w: [] for w in wanted}
        for p in params:
            if p.get("name") != "property":
                continue
            parts = _parts(p)
            if parts.get("code") in found:
                found[parts["code"]].append({
                    "map_type": "IS-A" if parts["code"] == "parent" else "HAS-CHILD",
                    "to_system": uri,
                    "to_concept_code": parts.get("value"),
                    "to_concept_name": parts.get("description"),
                })
        if relationship == "parents":
            return {"parents": found["parent"][:limit]}
        if relationship == "children":
            return {"children": found["child"][:limit]}
        return {"direction": "from", "by_relationship": {
            "IS-A": found["parent"][:limit], "HAS-CHILD": found["child"][:limit]}}


def _outcome_text(body: Any, response: httpx.Response) -> str:
    if isinstance(body, dict) and body.get("resourceType") == "OperationOutcome":
        texts = [i.get("diagnostics") or (i.get("details") or {}).get("text")
                 for i in body.get("issue") or []]
        joined = "; ".join(t for t in texts if t)
        if joined:
            return joined[:400]
    return response.text[:400]
