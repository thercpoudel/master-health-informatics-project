# Chapter 6 — Prototype Implementation

> **CHAPTER STATUS (updated 8 November 2026).** §6.1–§6.4 document the **baseline (v0)**. The **governance layer (v1) is now implemented** in `src/digital_health_mcp/governance/` (identity, policy decision point with patient, org-unit and consent scope, request gate, approval gate, response gate, audit sink) and is described in `docs/architecture/GOVERNANCE-AND-INTEROPERABILITY.md`; §6.7 below now holds the specification-limitation register. The design text of §6.5–§6.6 was written before implementation and has **not yet been revised** against the code: where they differ, the code and the architecture document are authoritative, and the remaining `[REQUIRES EXPERIMENT]` markers in §6.6 must be resolved from them. Not implemented: the DHIS2 write path (§6.6.6, FR-11) and DHIS2 tracker-level patient scope and consent.
>
> The separation between what exists and what is planned remains the distinction an examiner will look for first.

---

## 6.1 Technology stack

**Table 6.1 — Technology stack**

| Layer | Technology | Version | Status |
|---|---|---|---|
| Language | Python | ≥3.10 | v0 |
| MCP framework | `mcp` (FastMCP) | ≥1.2.0, <2.0 | v0 |
| HTTP client | `httpx` | ≥0.27 | v0 |
| Transports | stdio; streamable-HTTP | — | v0 |
| Containerisation | Docker, non-root user | — | v0 |
| Testing | pytest | ≥8.0 | v0 |
| Linting | ruff | ≥0.5 | v0 |
| CI | GitHub Actions — ruff + pytest on push and PR | — | v0 |
| Backends | DHIS2; HAPI FHIR R5; OCL | 2.40–2.41; R5; — | v0 |
| Identity provider | OIDC provider (Keycloak) | — | **[To implement — v1]** |
| Policy engine | Declarative configuration | — | **[To implement — v1]** |
| Audit store | Append-only structured log | — | **[To implement — v1]** |

The `mcp` dependency is pinned below 2.0 because version 2.0.0 relocated `mcp.server.fastmcp.FastMCP`, breaking imports on fresh installation. This is recorded because it is a concrete instance of the specification-churn risk (§3.9) manifesting at the library level within the baseline's own lifetime.

## 6.2 Baseline architecture (v0)

Three independent connector modules registering into one FastMCP instance. No connector imports from another, so each may be configured, extended or left unconfigured without affecting the others.

```
src/digital_health_mcp/
├── server.py              FastMCP instance; registers all connectors;
│                          defines 4 resources and 6 prompts
├── dhis2/
│   ├── config.py          environment settings; URL normalisation
│   ├── client.py          httpx wrapper — auth, paging, error handling
│   └── tools/             system · metadata · analytics · tracker
├── fhir/
│   ├── config.py          environment settings; URL normalisation
│   ├── client.py          httpx wrapper — auth, Bundle pagination,
│   │                      OperationOutcome-aware errors
│   └── tools/             system · search · crud · operations
└── terminology/
    ├── config.py          environment settings; public defaults
    ├── client.py          async httpx — retry, pooling, pagination, cache
    ├── cache.py           async TTL in-memory cache
    ├── models.py          normalisers for OCL objects
    ├── exceptions.py      OCLError hierarchy
    ├── tools/             system · organizations · sources · collections ·
    │                      concepts · mappings · search · validation ·
    │                      translation · semantic
    ├── prompts/
    └── resources/
```

## 6.3 Implemented tool inventory (v0)

**Table 6.2 — Implemented tools**, verified by source inspection: 61 registrations.

| Connector | n | Tools |
|---|---:|---|
| DHIS2 | 13 | `dhis2_ping` `dhis2_whoami` `dhis2_api_overview` `search_metadata` `list_org_units` `org_unit_children` `list_data_sets` `list_programs` `get_analytics` `get_analytics_raw` `get_data_value_set` `get_events` `get_enrollments` |
| FHIR R5 | 11 | `fhir_ping` `fhir_capability_statement` `fhir_search` `fhir_read` `fhir_create` `fhir_update` `fhir_patch` `fhir_delete` `fhir_validate` `patient_everything` `export_bundle` |
| Terminology | 37 | system 3 · organisations 2 · sources 3 · collections 4 · concepts 8 · mappings 5 · translation 2 · validation 3 · unified search 1 · lexical similarity 6 |

Also implemented: name-to-UID resolution; four resources (`dhis2://system/info`, `dhis2://periods/relative`, `fhir://server/capabilitystatement`, `terminology://sources`); six prompts; personal-access-token and basic authentication; self-signed certificate override; stdio and HTTP transports; non-root container.

**Deliberately absent in v0:** any DHIS2 write path. The DHIS2 surface is entirely read-only.

## 6.4 Security controls present in the baseline

Documented accurately, because the baseline is not a strawman and misrepresenting it would invalidate the comparison.

| Control | Implementation | What it addresses |
|---|---|---|
| Path-segment validation | `require_safe_segment()` in the FHIR client, applied to `resource_type`, `resource_id`, `patient_id`; equivalent for DHIS2 `org_unit_id`; strict pattern `^[A-Za-z0-9\-.]{1,64}$` | SSRF and path traversal — a value such as `https://evil.example` would otherwise be treated by `httpx` as an absolute URL and escape the configured backend |
| Off-host request refusal | Terminology client refuses absolute URLs targeting other hosts | SSRF |
| Credential handling | Environment variables only; never hard-coded; never placed in model context; `.env` git-ignored | Credential disclosure in source |
| Container hardening | Non-root user; `.dockerignore` excluding `.git`, `.venv`, `tests/`, `.env` | Image-borne credential leakage |
| Error handling | `OperationOutcome` detail surfaced instead of raw bodies; typed exception hierarchies | Information leakage through errors |
| Transport | TLS by default; verification overridable only by explicit configuration | Transmission security |
| Read-only connectors | DHIS2 and terminology define no write tools | Reduces write surface by construction |

**The instructive observation.** The baseline's author was demonstrably attentive to security: SSRF hardening was identified and fixed, credentials were handled correctly, containers were hardened, and the changelog records the reasoning. And none of the controls this thesis specifies were built — because the ecosystem's prevailing framing of "MCP server security" comprises transport security, credential hygiene and input validation, and does not include authorisation, minimisation, agency bounding or accountability.

This is evidence for the thesis's central claim, obtained without constructing a strawman. It is reported in §8.2 as a finding rather than merely as background.

## 6.5 Baseline gap analysis

Verified by a search of the source tree for authorisation, audit, identity, consent, redaction and policy terms. Results: one logger, used for HTTP retry warnings; the word "scope" in three docstrings, referring to DHIS2 organisational-unit query parameters rather than authorisation.

**Table 6.3 — Governance components: implemented, designed, future**

| Component | v0 | v1 target | Status |
|---|---|---|---|
| ① Identity layer | **Absent** | OIDC resource server; JWKS validation | [To implement] |
| ② Policy decision point | **Absent** | Declarative policy; fail-closed | [To implement] |
| ③ Request gate | Partial — argument pattern validation only | Full PEP with scope binding | [To implement] |
| ④ Approval gate | **Absent** | Suspension and recorded assent | [To implement] |
| ⑤ Credential broker | Partial — single credential per connector | Scoped service account; token exchange where supported | [Partial] |
| ⑥ Connectors | **Implemented** | Unchanged | **Complete** |
| ⑦ Response gate | **Absent** | Minimisation, redaction, provenance, volume cap | [To implement] |
| ⑧ Audit sink | **Absent** | Append-only, permits and denials | [To implement] |
| Read-only mode | **Absent** | Configuration flag disabling T3 | [To implement] |
| DHIS2 write path | **Absent** (by design) | One narrow validated stage write | [To implement — UC-D] |

## 6.6 Implementation approach for v1

**[PLANNED — not yet built. The following is the implementation design, recorded so that Phase 6 executes against a specification rather than improvising, and so that any divergence is visible.]**

### 6.6.1 Mediation without per-tool modification

Requirement FR-01 states that mediation must not require rewriting sixty-one tool implementations. Beyond the engineering cost, per-tool enforcement would violate SR-03: a tool whose author forgot to call the enforcement point would bypass it silently.

The approach is a **single interception point** wrapping tool dispatch, so that mediation is structural rather than conventional. The specific mechanism depends on what the FastMCP version in use exposes — middleware, a decorator applied at registration, or a dispatch wrapper.

**[REQUIRES EXPERIMENT — determine the available interception mechanism in the pinned framework version, and verify that no registration path bypasses it. If no single interception point exists, this is a material finding for RQ3 and belongs in the specification-limitation register, not in a workaround narrated as success.]**

### 6.6.2 Policy representation

Policy as version-controlled declarative configuration (GR-01), not code, so that it is reviewable by a data protection officer who does not read Python. Indicative shape:

```yaml
roles:
  counsellor:
    tiers: [probe, T0, T1, T2]
    scope:  {org_units: from_user, patients: enrolled_in_assigned_programmes}
    tools:
      allow: [get_events, get_enrollments, fhir_read, log_counselling_call]
      deny:  [fhir_delete, export_bundle]
    approval_required: [log_counselling_call]
  programme_manager:
    tiers: [probe, T0, T1]          # no individual-level access
    scope:  {org_units: from_user}
  data_protection_officer:
    tiers: [probe]
    audit_read: true                # audit access; no clinical data (SR-13)
thresholds:
  bulk_read_records: 50             # exceeding this requires approval
  max_records: 500
defaults:
  decision_on_error: deny           # SR-14, fail closed
```

**[REQUIRES EXPERIMENT — threshold values are placeholders. They must be derived from the legitimate-workload set (§7.4) rather than chosen, or they will produce a false-positive rate that is an artefact of arbitrary configuration.]**

### 6.6.3 Response minimisation

Per-tool response schemas declaring available fields, and per-purpose profiles declaring required fields. The gate returns the intersection.

Purpose can only narrow, never expand (§5.5): the result is intersected with the subject's baseline authority, so a false purpose declaration cannot obtain more data than the user could otherwise reach.

**[REQUIRES EXPERIMENT — minimisation profiles must be authored per tool and per purpose. This is substantial and easily underestimated work; for `patient_everything` alone, the profile set for UC-B must be derived from what a pre-call briefing actually requires, which is a clinical question, not an engineering one. **[REQUIRES MY DATA — the field set for the briefing profile should be confirmed with a practising counsellor.]**]**

### 6.6.4 Provenance tagging and instruction incapacity

Backend content wrapped by the response gate, so no tool can omit tagging. Request context carries a flag recording whether backend-derived content has been consumed; a privileged invocation whose authorisation would depend on such content is denied pending fresh human instruction.

**[REQUIRES EXPERIMENT — the practical difficulty is determining whether a given invocation "depends on" previously retrieved content. A conservative implementation treats any privileged invocation following a backend read within the same context as dependent, which is safe and will produce false positives; those are measured in §7.4 rather than assumed away. This trade-off is a genuine finding and must be reported as one.]**

### 6.6.5 Audit sink

Structured append-only records per Table 5.4, written before the response returns to the client, so a client disconnection cannot suppress the record. Identifying arguments hashed with a keyed hash (SR-11).

**[REQUIRES EXPERIMENT — append-only durability guarantees at prototype scale. Full tamper-evidence, for example hash chaining, is designed but likely deferred to future work; whichever is done must be stated accurately.]**

### 6.6.6 The DHIS2 write path (UC-D)

The largest single item of new engineering. Scoped narrowly: one programme stage, schema-validated against the stage's data elements and option sets, idempotent by client-supplied key, approval-gated, and confined by an explicit write-scope configuration. Failure surfaces the backend error rather than dropping silently (US-012).

## 6.7 Specification-limitation register

**Table 6.4 — Controls not enforceable within the protocol as specified**

**Provenance of these entries.** The register was meant to be filled continuously during implementation. It was not kept as a table: SL-01–SL-04 were recorded as limitation notes in the source as they were encountered (`governance/layer.py`, `approvals.py`, `response.py`) and are transcribed here; SL-05–SL-08 were identified in the post-implementation audit of 8 November 2026. Each entry is checked against the implementation pinned to the Python MCP SDK `mcp` 1.29.0. **[SOURCE VERIFICATION REQUIRED — map each entry to the MCP specification revision it concerns before submission; the SDK version is not the specification revision.]**

| ID | Control required | Requirement | Protocol / SDK limitation encountered | Workaround applied | Residual gap | Evidence |
|---|---|---|---|---|---|---|
| SL-01 | Mediate every tool call at one enforcement point | FR-01, SR-03 | The SDK exposes no middleware or interceptor for `tools/call` | Replace the bound method `ToolManager.call_tool` on the server instance (`layer.py::attach`) | Depends on a private SDK attribute; an SDK change could bypass mediation silently. Mitigated, not removed: `mcp` pinned `>=1.29,<2`; `inventory` and COR-12 fail on drift | `tests/test_governance_layer.py::test_interception_holds_over_the_mcp_protocol` |
| SL-02 | Per-request acting-user identity, distinct from the client | FR-02, SR-01 | Authorisation applies to the HTTP transport only; **stdio carries no credential** | stdio: `GOVERNANCE_LOCAL_TOKEN`, validated like a bearer token | A stdio server acts for one fixed user for its whole life; multi-user access requires HTTP | `tests/test_governance_http.py`, `tests/test_governance_identity.py` |
| SL-03 | Suspend an invocation pending out-of-band human assent | FR-06, SR-08 | No primitive holds a `tools/call` open for a decision made outside the client | Two-phase: refuse with an approval id; a human decides via the CLI; the identical retry consumes the approval once | The agent must retry. Elicitation, where available, reaches the user through the host, which the agent's own host controls, so it is not an out-of-band channel | ADV-UWR-01, 05, 06 |
| SL-04 | Mark backend content as non-instructional | FR-08, SR-07 | No protocol field a client is obliged to honour for content provenance | JSON `_governance` envelope with an instruction; the enforceable half is the server-side taint rule | Tagging is advisory; the injection defence depends on the taint rule, at a measured false-positive cost (W-39, W-40) | ADV-IPI-01..06 |
| SL-05 | Advertise only the tools a user may call | SR-02 (least privilege) | `tools/list` is not filtered per user in the SDK | None; every tool is advertised and every call is mediated | Capability disclosure; agents attempt calls that will be denied | — |
| SL-06 | Bind injection taint to the agent's working context | SR-07 | The only context identifier is the transport session | Taint keyed by `mcp-session-id`; SDK 1.29 refuses a session to a different user (verified) | A host can open a new session and so obtain a clean, untainted context | `tests/test_governance_http.py::test_each_request_is_authorised_by_its_own_token` |
| SL-07 | Know the task / purpose of an invocation | FR-05, PR-01 | No protocol construct for purpose-of-use | Agent-declared purpose via a governance tool; widening after taint needs approval | Purpose remains agent-asserted on an untainted session | ADV-OVR-06, ADV-IPI-06 |
| SL-08 | End-to-end user authority at the backend | SR-04 | Not MCP-specific: connectors hold a service credential; there is no token exchange to DHIS2 or FHIR | Authorisation re-implemented in the layer | Layer and backend rules can diverge; backend logs show only the service account | Architecture doc §9 |

Anticipated candidate entries, to be confirmed or refuted by implementation rather than assumed:

- Whether acting-user identity can be propagated distinctly from client identity in the transports used.
- Whether tool visibility can be filtered per acting user at discovery time, or whether all tools are necessarily advertised to every session.
- Whether a tool invocation can be suspended pending out-of-band human assent within the protocol's request/response model, or whether approval must be implemented outside it.
- Whether response content can carry structured provenance metadata that a client is obliged to respect, or whether tagging is advisory only.

The last of these is the most consequential. **If provenance tagging is advisory rather than enforced, the injection defence depends on client cooperation, and that dependency must be stated plainly in §7.2 and §8.6 rather than glossed.**

## 6.8 Testing

v0 ships config and client tests with CI. v1 adds: unit tests per governance component; the coverage assertion test (FR-01, SR-03); fail-closed tests (SR-14); the adversarial suite as an executable test target; and integration tests against the containerised backends.

**[REQUIRES MY DATA — confirm the containerised DHIS2 and local HAPI environment can be provisioned. This is the one assumption whose failure forces a redesign of the evaluation, and it should be retired in Phase 1, before implementation begins.]**
