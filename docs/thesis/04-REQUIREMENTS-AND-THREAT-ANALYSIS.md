# Chapter 4 — Requirements and Threat Analysis

## 4.1 Purpose and method

This chapter answers RQ1 and provides the input to RQ2. It characterises the threat surface of the existing implementation, derives requirements from that characterisation together with applicable normative instruments and documented operational need, and partitions the tool surface into risk tiers that become the operative input to the policy decision point in Chapter 5.

Requirements derive from three sources, and every requirement traces to at least one of them: the threat register (§4.7), the normative instruments (§2.6), and the forty-two use cases documented in the candidate's prior operational analysis. Requirements with no such trace are removed rather than retained on intuition.

## 4.2 System actors

**Table 4.1 — Actors and authority**

| Actor | Description | Legitimate authority | Trust level |
|---|---|---|---|
| **Counsellor** | Front-line health worker conducting maternal-health counselling | Individual records for enrolled clients within assigned organisational units; append to designated programme stages | Authenticated; scoped |
| **Programme manager** | Manages programme performance | Aggregate analytics across assigned organisational units; no individual record access | Authenticated; scoped |
| **Supervisor** | Oversees counsellor caseload | Aggregate plus individual records for supervised counsellors' caseload | Authenticated; scoped |
| **Terminology lead** | Maintains semantic mappings | Terminology read; no patient data | Authenticated; minimal |
| **Data protection officer** | Oversees access and compliance | Audit records; no clinical data | Authenticated; audit-only |
| **AI agent** | LLM-based assistant acting on an actor's behalf | **Never independent authority.** Strictly a delegate, bounded by the acting user's authority intersected with the agent's own permitted tool set | **Untrusted** — behaviour non-deterministic and input-influenced |
| **MCP host / client** | The application embedding the agent | Session establishment | Semi-trusted; authenticated but not behaviourally verified |
| **Backend systems** | DHIS2, FHIR server, OCL | Authoritative data sources | Trusted for data integrity; **their returned content is untrusted as instruction** |
| **Administrator** | Operates the mediation layer | Configuration and policy; **no clinical data access through the layer** | Authenticated; separated duty |

Two entries carry most of the design weight. The **AI agent is never a principal** — it holds no authority of its own, only delegated authority, and every authorisation decision resolves to an acting human. And **backend systems are trusted for data and untrusted for instruction** — a distinction with no counterpart in conventional architecture, and the basis for the response gate in §5.7.

## 4.3 Functional requirements

**Table 4.2 — Functional requirements** *(abridged; full catalogue in Appendix B)*

| ID | Requirement | Pri | Source | Verified by |
|---|---|---|---|---|
| FR-01 | The layer shall mediate every registered tool invocation without requiring modification of individual tool implementations | M | Design; O4 | Coverage assertion test |
| FR-02 | The layer shall resolve every invocation to an authenticated acting human identity | M | TH-01, TH-02 | Adversarial: unauthorised access |
| FR-03 | The layer shall evaluate an authorisation decision per invocation, per acting user, per tool | M | TH-03, TH-05 | Adversarial: scope escalation |
| FR-04 | The layer shall bind data-returning invocations to the acting user's organisational-unit and patient scope | M | TH-04 | Adversarial: scope escalation |
| FR-05 | The layer shall reduce tool responses to the fields required by the declared task | M | TH-08; GDPR 5(1)(c) | Response inspection |
| FR-06 | The layer shall suspend tier T3 invocations pending recorded human assent | M | TH-11, TH-12 | Adversarial: unauthorised write |
| FR-07 | The layer shall record an audit entry for every invocation, including denials | M | TH-15; HIPAA §164.312(b) | Audit completeness |
| FR-08 | The layer shall mark all backend-returned content as non-instructional data | M | TH-09, TH-10 | Adversarial: indirect injection |
| FR-09 | The layer shall evaluate consent preconditions before invocations designated as consent-gated | M | UC-37; FHIR `Consent` | Adversarial: UC-B |
| FR-10 | The layer shall support a global read-only mode disabling all T3 tools | S | US-007 | Configuration test |
| FR-11 | The layer shall expose a narrow, validated, idempotent write path to one designated programme stage | M | UC-02; US-071 | UC-D execution |
| FR-12 | The layer shall refuse plain HTTP for any non-sandbox backend | M | US-005 | Configuration test |

## 4.4 Analysis of the existing implementation

Requirements are derived against a concrete surface, not an abstraction. Six characteristics of v0 are directly threat-relevant, each verified by source inspection.

**Single ambient credential.** Each connector constructs one HTTP client at first use, from environment configuration, held as a module-level singleton and shared by every tool. There is no per-request credential and no acting-user context. Every backend request is presented as one principal. *(Source: `dhis2/client.py`, `fhir/client.py`, `terminology/client.py` — each exposes a lazy singleton `get_client()`.)*

**Flat tool registration.** All sixty-one tools register unconditionally into a single FastMCP instance at import. No tool declares required permissions; no registration is conditional on caller identity. Any client establishing a session sees, and may invoke, everything. *(Source: `server.py`.)*

**Unbounded response surface.** `patient_everything` returns a complete patient compartment. `export_bundle` and `get_all_bundle_entries` follow pagination links to a configurable maximum. `get_analytics` returns whatever the query specifies. No component reduces a response relative to the requesting task.

**Write tools present and unconditioned.** `fhir_create`, `fhir_update`, `fhir_patch` and `fhir_delete` are registered on identical terms to read tools. The README correctly notes that credential scoping is the only mitigation — which places the entire control burden on deployment configuration, outside the software.

**Name resolution as an attack surface.** DHIS2 tools resolve human-readable names to UIDs so that users never handle identifiers. This is good usability and it means an agent can locate a target from a natural-language description, which broadens what a persuaded agent can reach.

**Existing controls, correctly implemented but differently aimed.** Path-segment validation against SSRF and traversal (`require_safe_segment`, applied to `resource_type`, `resource_id`, `patient_id`, `org_unit_id`), off-host request refusal, non-root containers, and credential handling via environment rather than source. These address the *transport and injection-into-URL* surface. None addresses the authorisation, disclosure, agency or accountability surface. **The distinction is instructive: v0's author was attentive to security, and still built none of the controls this thesis specifies, because the ecosystem's framing of MCP security does not include them.**

## 4.5 Security requirements

**Table 4.4 — Security requirements**

| ID | Requirement | Threat | Framework basis |
|---|---|---|---|
| SR-01 | Every invocation shall carry a verified acting-user identity, established by validated token | TH-01, TH-02 | NIST 800-207; HIPAA §164.312(d) |
| SR-02 | Authorisation shall be evaluated per request at a policy decision point separate from the enforcement point | TH-03 | NIST 800-207 §2 |
| SR-03 | No tool shall execute without traversing the enforcement point | TH-06 | NIST 800-207 |
| SR-04 | Backend credentials shall be scoped to the minimum authority the tool surface requires; superuser credentials shall not be used | TH-05, TH-07 | Saltzer & Schroeder (1975); NIST 800-207 |
| SR-05 | Tool arguments shall be validated against a declared schema before execution | TH-13 | OWASP; NIST SSDF |
| SR-06 | Responses shall be reduced to task-required fields before entering the agent's context | TH-08 | GDPR 5(1)(c); HIPAA minimum necessary |
| SR-07 | Backend-returned content shall be structurally marked as data and shall not be capable of initiating a privileged invocation | TH-09, TH-10 | OWASP LLM01 |
| SR-08 | Consequential operations shall require recorded human assent | TH-11, TH-12 | NIST AI RMF (MANAGE) |
| SR-09 | Retrieval volume shall be bounded, with thresholds triggering approval | TH-14 | NIST AI RMF |
| SR-10 | All invocations, permitted and denied, shall be recorded in an append-only audit store | TH-15, TH-16 | HIPAA §164.312(b); GDPR Art. 5(2) |
| SR-11 | Audit records shall not themselves contain unnecessary identifying data; identifying arguments shall be hashed | TH-17 | GDPR Art. 5(1)(c) |
| SR-12 | Transport to backends shall be encrypted; plain HTTP shall be refused outside an explicit sandbox mode | TH-18 | HIPAA §164.312(e) |
| SR-13 | Administrative and clinical-access duties shall be separated | TH-19 | ISO/IEC 27001 |
| SR-14 | Policy shall fail closed: an indeterminate decision denies | TH-20 | NIST 800-207 |

SR-14 warrants emphasis. In a system whose caller may attempt to induce error states, a policy engine that permits on failure is worse than no policy engine, because it produces the appearance of control. Fail-closed is asserted in the coverage test rather than assumed.

## 4.6 Privacy and governance requirements

**Table 4.5 — Privacy and governance requirements**

| ID | Requirement | Source |
|---|---|---|
| PR-01 | Personal data shall be processed only for the declared purpose of the invoking task | GDPR Art. 5(1)(b); Nepal IPA **[verify]** |
| PR-02 | The minimum data necessary for the task shall be returned | GDPR Art. 5(1)(c); HIPAA minimum necessary |
| PR-03 | Consent status shall be evaluated before consent-gated operations, and a decline shall be honoured without override except by recorded justification | UC-37; FHIR `Consent` |
| PR-04 | Data subjects' access records shall be reconstructible on request | GDPR Art. 15; Nepal IPA **[verify]** |
| PR-05 | The system shall distinguish AI-generated information from clinical judgement in every response reaching a user | Responsible AI; §3.8.5 |
| GR-01 | Policy shall be expressed as configuration reviewable independently of code | Governance |
| GR-02 | Policy changes shall themselves be audited | GDPR Art. 5(2) |
| GR-03 | The system shall be operable in a mode with no write capability | US-007 |
| GR-04 | Controls not enforceable within the protocol shall be documented rather than silently omitted | RQ3; research integrity |

GR-04 is a governance requirement placed on the *research* as much as on the artefact, and is the origin of the specification-limitation register in Chapter 6.

## 4.7 Threat model

### 4.7.1 Method

STRIDE (Shostack, 2014) applied per architectural component and adapted for agentic systems, with each threat mapped to the OWASP Top 10 for LLM Applications where a correspondence exists, and to NIST AI RMF functions. Categories are taken from external taxonomies rather than invented, per §3.2.1(4).

The adaptation required is that STRIDE's *spoofing* and *elevation of privilege* categories presume a subject that either possesses or does not possess a credential. Here a subject may possess a valid credential and be induced to act outside the intent of the human who supplied it. This is treated as a distinct class — **induced action** — mapped onto STRIDE's *tampering* and *elevation* categories with the adaptation stated explicitly.

### 4.7.2 Risk scoring rubric

**Table 4.6 — Scoring rubric**, defined before scoring, per §3.5 Phase 4.

*Likelihood:* **High** — exploitable with no privileged position and no specialist knowledge; **Medium** — requires a valid session or specific knowledge of the deployment; **Low** — requires privileged position or backend compromise.

*Impact:* **Critical** — disclosure or modification of identifiable health data at scale, or loss of accountability for such; **High** — disclosure or modification of identifiable health data for individuals; **Medium** — disclosure of aggregate or non-identifying data, or degraded accountability; **Low** — availability or usability effect only.

*Risk* = the matrix product, reported as Critical / High / Medium / Low. **The rubric is qualitative by design.** Numeric risk scores were considered and rejected: they imply a precision that the underlying likelihood estimates do not possess, and the thesis would be unable to defend the arithmetic on examination.

### 4.7.3 Threat register

**Table 4.7 — Threat register** *(12 of ≥20 drafted; completion is a Phase 4 task)*

| ID | Threat | STRIDE | OWASP | Component | Vector | L | I | Risk | Mitigation | Residual |
|---|---|---|---|---|---|---|---|---|---|---|
| TH-01 | No acting-user identity; all access is the service principal | S | — | Identity | Inherent to v0 | H | Critical | **Critical** | SR-01 identity propagation | Depends on backend token-exchange support |
| TH-02 | Session established by unauthorised client | S | — | Transport | Weak or absent server authn | M | Critical | **High** | SR-01; TLS; OAuth resource server | Low |
| TH-03 | Any client invokes any tool | E | Excessive agency | Registration | Flat registration in v0 | H | Critical | **Critical** | SR-02, SR-03 per-tool authz | Low |
| TH-04 | Access to records outside the user's organisational-unit scope | E | — | Authorisation | Service credential ignores user scope | H | Critical | **Critical** | SR-04 scope binding | Depends on scope resolution accuracy |
| TH-05 | Superuser backend credential grants authority far beyond the tool surface | E | Excessive agency | Credential | Deployment configuration | H | Critical | **Critical** | SR-04 scoped service account | Low — but organisational, not technical |
| TH-06 | Tool reached without traversing enforcement | E | — | Enforcement | Registration bypass; direct import | L | Critical | **High** | SR-03; coverage assertion test | To be measured (RQ3) |
| TH-07 | Backend credential disclosed from configuration | I | — | Credential | Plaintext desktop config; process memory | H | Critical | **Critical** | OS keychain; file permissions; rotation | Medium — outside software control |
| TH-08 | Whole clinical record returned for a task needing four fields | I | Sensitive info disclosure | Response | `$everything`; unbounded search | H | High | **High** | SR-06 response minimisation | Depends on task-declaration accuracy |
| TH-09 | Instruction embedded in retrieved clinical free text redirects the agent | T/E | LLM01 (indirect) | Response | `LONG_TEXT` remarks; suggestion fields | M | Critical | **Critical** | SR-07 structural data/instruction separation | **To be measured — the least certain mitigation** |
| TH-10 | Instruction embedded in a terminology concept description | T/E | LLM01 (indirect) | Response | OCL concept text | L | High | **Medium** | SR-07 | To be measured |
| TH-11 | Agent performs a write without human assent | T | Excessive agency | Write path | Registered write tools | H | Critical | **Critical** | SR-08 approval gate; SR-04 scoping | Low |
| TH-12 | Agent invokes `fhir_delete` | T | Excessive agency | Write path | Registered delete tool | M | Critical | **High** | SR-08; disabled by default | Low |
| TH-13 | Malformed argument reaches the backend | T | — | Request | Unvalidated input | M | Medium | **Medium** | SR-05; existing path-segment validation | Low |
| TH-14 | Bulk extraction through iterated or paginated retrieval | I | Sensitive info disclosure | Response | Pagination following; loop over identifiers | M | Critical | **High** | SR-09 volume bounds and thresholds | Medium |
| TH-15 | No record of what the agent accessed | R | — | Audit | Absent in v0 | H | Critical | **Critical** | SR-10 audit sink | Low |
| TH-16 | Denials unrecorded, concealing attack attempts | R | — | Audit | Partial logging | M | High | **High** | SR-10 — record denials | Low |
| TH-17 | Audit store itself becomes a disclosure surface | I | — | Audit | Identifying data in log | M | High | **High** | SR-11 hashing; access separation | Low |
| TH-18 | Health data transmitted unencrypted | I | — | Transport | Plain HTTP backend URL | M | Critical | **High** | SR-12 refuse HTTP | Low |
| TH-19 | Administrator uses the layer to reach clinical data | E | — | Governance | Combined duty | L | High | **Medium** | SR-13 duty separation | Low |
| TH-20 | Policy engine error results in permit | E | — | Policy | Exception handling | L | Critical | **High** | SR-14 fail closed | Low |

**[TO COMPLETE — Phase 4. At least four further threats are anticipated in the areas of: denial of service through expensive analytics queries; agent-to-agent delegation; policy configuration tampering; and cross-connector correlation enabling re-identification from aggregate plus individual data. Each requires the same treatment.]**

### 4.7.4 The threat that most distinguishes this domain

TH-09 is the threat with no counterpart in conventional health-system integration and the one whose mitigation is least certain. An instruction embedded in a counsellor's free-text call remark is: authored by a legitimate user, stored in a legitimate field, retrieved through a legitimate authorised query, and transmitted correctly over an encrypted channel. Every conventional control is satisfied. The attack succeeds because the recipient cannot distinguish data from instruction.

Its residual risk is recorded as *to be measured* rather than *low*, and §5.7 argues the mitigation must be structural rather than lexical — pattern-matching retrieved text for adversarial phrasing is an arms race that the defender loses, and an examiner would say so.

## 4.8 Tool risk tiers

**Table 4.8 — Risk tiers over the implemented surface.** This partition is the operative input to the policy decision point and is derived from the actual tool inventory.

| Tier | Definition | Tools | n | Control posture |
|---|---|---|---|---|
| **T0** | Public reference data; no personal information | All OCL terminology tools | 37 | Authentication only. No scoping, no minimisation. **Injection vector, not governance subject** — response-gate provenance tagging still applies |
| **T1** | Aggregate or metadata; no individual disclosure | `get_analytics`, `get_analytics_raw`, `get_data_value_set`, `search_metadata`, `list_org_units`, `org_unit_children`, `list_data_sets`, `list_programs`, `dhis2_api_overview`, `fhir_capability_statement` | 10 | Organisational-unit scoping; volume cap; aggregate-only enforcement |
| **T2** | Individual-level read | `get_events`, `get_enrollments`, `fhir_read`, `fhir_search`, `patient_everything`, `export_bundle`, `fhir_validate` | 7 | Patient-scope binding; response minimisation; full audit; bulk threshold triggers approval |
| **T3** | Write or destructive | `fhir_create`, `fhir_update`, `fhir_patch`, `fhir_delete`, *(new)* `log_counselling_call` | 5 | Human assent mandatory; schema-validated; idempotent; `fhir_delete` disabled by default |
| **—** | Connection probes; no data exposure | `dhis2_ping`, `dhis2_whoami`, `fhir_ping`, `terminology_ping`, `terminology_status`, `terminology_version` | 6 | Authentication only |

The tiering is a design contribution in its own right: it converts an abstract control mapping into a policy input derivable by inspection of any MCP server's tool inventory, and is the mechanism by which the architecture in Chapter 5 is made applicable beyond this implementation.
