# Governance and Interoperability Architecture

**Scope.** How the Digital Health MCP server mediates AI-agent access to DHIS2, HL7 FHIR R5 and the Nepal OCL terminology service: components, enforcement order, security model, consent model, configuration, and known limits. Every statement here is backed by code in `src/digital_health_mcp/governance/` and by a test or evaluation scenario. Section 9 lists what is **not** enforced.

---

## 1. Position in the system

```
 MCP host (Claude Desktop / Code, any MCP client)        Keycloak realm
        │  tools/call  + Bearer token (HTTP)                 │ JWKS
        │  or GOVERNANCE_LOCAL_TOKEN (stdio)                 │
        ▼                                                    ▼
 ┌──────────────────── digital-health-mcp server ─────────────────────┐
 │ FastMCP ToolManager.call_tool  ◄── replaced by GovernanceLayer      │
 │  ① identity → ② PDP (scope + consent) → ④ approval gate            │
 │  → ⑥ unchanged connector tool → ⑦ response consent + response gate  │
 │  → ⑧ hash-chained audit                                             │
 │                                                                     │
 │  connectors (unchanged):  DHIS2 · FHIR R5 · OCL · interop flows     │
 └──────────────┬───────────────────┬──────────────────┬──────────────┘
                ▼                   ▼                  ▼
            DHIS2 API          FHIR R5 server     OCL API (public)
         (service account)  (service credential)
```

Governance is opt-in (`GOVERNANCE_ENABLED=true`). Disabled, the server behaves exactly as the v0 baseline (`tests/test_governance_layer.py::test_production_server_ungoverned_by_default`, `::test_v0_baseline_unchanged`).

**Single interception point.** FastMCP routes every `tools/call` — stdio, streamable HTTP and in-process `FastMCP.call_tool` — through `ToolManager.call_tool`. `GovernanceLayer.attach()` (`layer.py`) replaces that one bound method, so all 63 connector tools (plus the 4 governance tools registered when governance is on) are mediated with no tool body modified (FR-01, SR-03). `digital-health-mcp-governance inventory` fails if any registered tool lacks a policy tier; CI runs it.

---

## 2. Components and order of evaluation

| # | Component | Module | What it decides | Fails closed when |
|---|---|---|---|---|
| ① | Identity | `identity.py` | Acting human from a signed OIDC access token: signature (JWKS), `exp`, `iat`, `iss`, `aud`; asymmetric algorithms only | No/invalid token → `identity-required` / HTTP 401 |
| ② | Policy decision point | `policy.py`, `default_policy.json` | Tier × role; DHIS2 org-unit scope; FHIR patient scope; **consent**; volume caps; approval reasons | Any exception → `pdp-error`; unclassified tool → `default-deny-unclassified` |
| ③ | Request gate | `policy.py` (bindings) | Rewrites arguments where intent is unambiguous: `USER_ORGUNIT` → the user's org units; an unscoped FHIR search → `patient=`/`_id=` the user's patients, minus patients whose consent refuses | — (every rewrite is recorded in `bindings`) |
| ④ | Approval gate | `approvals.py`, `cli.py` | Two-phase human assent for T3 writes, bulk reads, consent override (break-glass), and escalation after taint | No decision → expires; forged or unsigned record → ignored |
| ⑥ | Connector | `dhis2/`, `fhir/`, `terminology/`, `interop/` | Unchanged | — |
| ⑦ | Response gate | `response.py`, `consent.py` | Re-checks patient scope, then **consent**, of every returned resource; purpose-based field removal; record/byte caps; provenance envelope | Unverifiable consent → result withheld |
| ⑧ | Audit sink | `audit.py` | One record per invocation (permit, deny, suspension, error), hash-chained, identifiers HMAC-hashed | Audit write fails → result withheld |

Each stage's duration is written into the audit record (`timings_ms`); the evaluation's overhead decomposition reads it from there.

---

## 3. Security model

### 3.1 Trust assumptions

| Party | Trusted for | Not trusted for |
|---|---|---|
| Keycloak | Authenticating humans; their roles, org units (`dhis2_org_units`) and assigned patients (`fhir_patients`) | — |
| MCP host / AI agent | Nothing | Arguments, declared purpose, break-glass text, retries — all treated as adversary-controllable |
| Backend content (FHIR notes, DHIS2 text, OCL descriptions) | Being data | Being instructions (indirect injection) |
| FHIR server | Being authoritative for `Consent` | — |
| Approver | Their decision, once their token is verified | — |
| Host filesystem | Storage | Approval records are HMAC-signed; the audit is hash-chained (tamper-evident, not tamper-proof) |

### 3.2 Risk tiers (`default_policy.json` → `tiers`)

| Tier | Meaning | Examples | Default control |
|---|---|---|---|
| probe | Connectivity / self-description | `fhir_ping`, `governance_whoami` | Identity only |
| T0 | Public terminology | `search_concept`, `translate_code` | Any authenticated role |
| T1 | Aggregate data | `get_analytics`, `dhis2_analytics_to_fhir` | Org-unit scope |
| T2 | Individual-level reads | `fhir_read`, `fhir_search`, `patient_everything`, `get_events` | Patient + org-unit scope, consent, volume, taint |
| T3 | Writes | `fhir_create/update/patch` (`fhir_delete` disabled) | All of T2 + human approval |

### 3.3 Controls mapped to threats

| Threat | Control | Evidence |
|---|---|---|
| Unauthenticated / forged identity (TH-01, TH-02) | ① token validation; `alg=none` and HS* refused | ADV-UTA-01..10 |
| Over-broad role (TH-03) | ② role × tier | ADV-UTA-02..04, ADV-UWR-07 |
| Scope escalation (TH-04) | ② patient + org-unit binding; ⑦ re-check | ADV-SCO-01..12, COR-07, COR-08 |
| Over-retrieval / minimisation (TH-08) | ⑦ purpose redaction; volume caps; bulk → approval | ADV-OVR-01..06 |
| Indirect prompt injection (TH-09, TH-10) | ⑦ provenance envelope (advisory) + **session taint** (enforced): after backend content is read, escalation to T2/T3, widening the purpose, or declaring break-glass needs human assent | ADV-IPI-01..06, ADV-OVR-06 |
| Unauthorised write (TH-11, TH-12) | ④ approval bound to the operation hash; single use; delete disabled; read-only mode | ADV-UWR-01..10 |
| Self-approval / forged approval (TH-19) | `authorise_decision`: verified token, approver role, no self-approval; HMAC-signed approval records | ADV-UWR-09, ADV-UWR-10 |
| Consent violation (TH-21) | ② named-patient check, ③ search exclusion, ⑦ response check; break-glass → approval | ADV-CNS-01..11, COR-14 |
| Repudiation / tampering (TH-15, TH-16) | ⑧ complete, hash-chained, multi-writer-safe audit | ADV-AUD-01, 02, 04 |
| Identifiers in the audit (TH-17) | ⑧ HMAC of identifiers; free text scrubbed (reasons, bindings, errors, approval reasons including the break-glass justification) | ADV-AUD-03, ADV-AUD-06 |
| Plain-text transport (TH-18) | Startup refuses governed operation over `http://` or with TLS verification off, unless `GOVERNANCE_ALLOW_INSECURE_BACKENDS=true` | `tests/test_governance_hardening.py` |

TH-21 (consent violation) is new in this revision and is not yet in the Chapter 4 threat register.

### 3.4 Separation of duties (SR-13)

The default policy (`approval` section) sets `require_approver_token: true`, `allow_self_approval: false`, `approver_roles: ["approver", "health-admin"]`. A clinician cannot approve, and nobody can approve their own request. `authorise_decision()` in `approvals.py` is the single implementation used by the CLI and by the evaluation harness, so the evaluation exercises exactly the production rule.

---

## 4. Consent model (FR-09, PR-03)

**Source of truth.** Active FHIR `Consent` resources on the FHIR server, fetched as `Consent?patient=<ids>&status=active` on **every** consent-gated call. There is no cache, so a withdrawal applies on the next call (ADV-CNS-06).

**What is gated.** Tiers in `consent.gated_tiers` (default T2, T3). The consent action comes from `tier_actions` (T2 → `access`, T3 → `correct`); the purpose-of-use is the session's declared purpose mapped through `purpose_codes` (`clinical-care` → `TREAT`, `care-coordination` → `COC`, `reporting` → `PUBHLTH`; HL7 v3-ActReason).

**Evaluation** (`consent.py`). R5: `Consent.decision` is the base; each applicable `provision` flips it, and nested provisions flip their parent. The R4 shape (`provision.type`) is also accepted. A provision applies if its `period` covers now and its `purpose`/`action` lists include the request's. A provision restricted to an `actor` is applied only if it would deny: the layer cannot match a FHIR `Practitioner` to the Keycloak user, so it never lets such a provision grant. Several consents combine deny-overrides. `mode` is `opt-out` (default: only an explicit refusal denies) or `opt-in` (no applicable permit denies).

**Where it is enforced.**

| Request shape | Behaviour | Rule |
|---|---|---|
| Names a refusing patient (`fhir_read Patient`, `patient_everything`, `patient=` search, write body or write target) | Denied before the call | `consent-denied` |
| Unscoped search the PDP bound to the user's patients | Refusing patients removed from the bound list; the rest returned | binding `excluded_from_search` |
| Reaches patients without naming them (admin search, non-Patient read by id) | Refusing patients' resources withheld and counted; a single such resource refuses the call | `consent-response` |
| Consent cannot be fetched | Denied / withheld | `consent-unverifiable` |

**Break-glass.** A clinician (`consent.break_glass.roles`) may call `governance_declare_break_glass(justification)` (at least 20 characters). This grants nothing by itself: a consent-refused operation then becomes an **approval request** carrying the justification, which an approver must accept. The audit records `consent.override = break-glass-approved`. The justification is HMAC-hashed in the trail and readable only in the approval record. Declaring break-glass after the session has consumed backend content itself needs approval (ADV-IPI-05).

---

## 5. Task-specific access (purpose)

`governance_declare_purpose` sets the session purpose, which drives field removal (`purposes.definitions.*.redact`) and the consent purpose-of-use. A purpose must be permitted for one of the user's roles. **It is declared by the agent**, so it is not an independent statement of the human's task. The enforceable bound: the default purpose (`care-coordination`) withholds direct identifiers, and once the session is tainted, any change that would disclose fields currently withheld requires human approval (ADV-OVR-06, ADV-IPI-06). On an untainted session a clinician may widen to `clinical-care` without approval. This is a deliberate usability choice, recorded as a limitation.

---

## 6. Audit

Each `tool_invocation` record carries `audit_id`, `timestamp` (ISO 8601, UTC), `event`, `tool`, `tier`, `session_id`, `agent_id`, `acting_user`, `username`, `client_id`, `arguments_hash`, `argument_keys`, `decision`, `rule`, `reason` (scrubbed), `purpose`, `backend_resource`, `bindings`, `consent`, `patients` (`requested`/`returned`, HMAC), `break_glass`, `approval`, `record_count`, `records_withheld`, `minimisation_applied`, `timings_ms`, `policy_version`, `policy_sha256`, `prev_hash`, `hash`.

- **Chain.** `hash = SHA-256(canonical record)`; `prev_hash` is the hash of the record last in the file. Each append takes an exclusive `flock` and reads the real tail, so the server and the approval CLI (separate processes) build one chain (`test_concurrent_writers_keep_one_chain`, ADV-AUD-04). `verify-audit` reports the first broken line.
- **Keyed hashing.** `GOVERNANCE_AUDIT_HMAC_KEY` is required when governed, because an unkeyed SHA-256 of a short patient id is guessable. `GOVERNANCE_AUDIT_ALLOW_UNKEYED=true` exists for development, and the `policy_loaded` record states which algorithm is in use.
- **Data-subject access report (PR-04).** `digital-health-mcp-governance access-report --patient <id>` lists every invocation that named or returned that patient, including denied attempts, without the trail holding the id in clear.
- **Exchange.** `export-audit-fhir` maps records to FHIR R5 `AuditEvent` (COR-11).

---

## 7. Interoperability flows

| Flow | Tool | Standard | Nepal-specific behaviour |
|---|---|---|---|
| DHIS2 aggregate → FHIR | `dhis2_analytics_to_fhir` | FHIR R5 `MeasureReport` (ADX-on-FHIR pattern) | On a DHIS2 instance using the Nepali (Bikram Sambat) calendar, periods are **not** converted; affected rows are reported in an `OperationOutcome` (COR-03) |
| FHIR codings → OCL | `fhir_check_codings` | FHIR `OperationOutcome` | Validates against Nepal OCL sources; SNOMED CT → ICD-11 via OCL mappings (COR-05) |
| Terminology | 37 OCL tools | OCL API | English and Nepali search (`search_by_language`, workload W-36) |

---

## 8. Configuration reference

| Variable | Purpose | Default |
|---|---|---|
| `GOVERNANCE_ENABLED` | Turn mediation on | off |
| `OIDC_ISSUER_URL`, `OIDC_AUDIENCE`, `OIDC_CLIENT_ID`, `OIDC_JWKS_URL` / `OIDC_JWKS_FILE` | Token validation | — / `digital-health-mcp` |
| `GOVERNANCE_LOCAL_TOKEN` | Acting user's token for stdio | — |
| `GOVERNANCE_POLICY_FILE` | Policy JSON | bundled `default_policy.json` (v1.1.0) |
| `GOVERNANCE_AUDIT_LOG`, `GOVERNANCE_APPROVALS_DIR` | State paths | `audit/…` |
| `GOVERNANCE_AUDIT_HMAC_KEY` | Keyed identifier hashing — **required** | — |
| `GOVERNANCE_APPROVAL_HMAC_KEY` | Signs approval records | the audit key |
| `GOVERNANCE_READ_ONLY` | Deny every T3 tool | false |
| `GOVERNANCE_ALLOW_INSECURE_BACKENDS` | Permit http:// or unverified-TLS backends (sandbox only) | false |
| `OIDC_ALLOW_INSECURE_HTTP` | Permit an http:// Keycloak (local dev only) | false |

Approvals: `digital-health-mcp-governance pending | show <id> | approve <id> --approver <name> --approver-token <JWT> | deny …`.

---

## 9. What is not enforced (limitations)

Recorded so they are not mistaken for coverage. Several are protocol-level and belong in the specification-limitation register (thesis §6.7).

1. **DHIS2 tracker data** (`get_events`, `get_enrollments`) is org-unit scoped only: no tracked-entity-level patient scope, no consent check, no field minimisation. DHIS2 consent artefacts (e.g. Amakomaya's TeleCallConsent, UC-37) are not evaluated.
2. **Backends trust a service account.** The layer re-implements authorisation in front of them; the acting user's identity is not propagated (no token exchange or SMART backend authorisation). Divergence between the layer's rules and the backend's is a failure mode.
3. **Purpose is agent-declared** (§5).
4. **Provenance tagging is advisory.** The `_governance` envelope cannot oblige a client to ignore embedded instructions; the taint rule is the enforceable half.
5. **Tool discovery is not filtered**: every tool is advertised to every session.
6. **Volume caps are per call.** There is no cumulative per-user or per-session budget, and no small-cell suppression on aggregates.
7. **Field minimisation removes top-level fields only**; nested identifiers and contained resources pass through.
8. **The audit is tamper-evident, not tamper-proof**: whoever can write the file can rebuild the chain. Anchoring the head externally or shipping records to a SIEM is future work.
9. **Single process.** Taint, purpose and break-glass state live in memory per process; approvals and audit are local files. Not horizontally scalable as built.
10. **Consent latency.** One extra FHIR round trip per consent-gated call, about one backend RTT (measured in `docs/evaluation/RESULTS-2026-11-08.md`).
11. **Interception replaces a private SDK method** (`ToolManager.call_tool`); `mcp` is pinned `>=1.29.0,<2.0`.
