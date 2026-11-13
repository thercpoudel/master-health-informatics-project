# Chapter 5 — Proposed Architecture

## 5.1 Design rationale

This chapter answers RQ2 and constitutes the principal technical contribution. It is a **proposed** architecture; §5.11 states precisely which parts are implemented in Chapter 6 and which remain designs.

Three principles govern the design, each traceable to a named source rather than to preference.

**No implicit trust; decide per request.** Following NIST SP 800-207, the layer establishes no standing trust in a session. Every invocation is evaluated individually against the acting user's authority, the tool's tier, and the task's declared purpose. A session that was permitted to invoke an aggregate query is not thereby permitted to invoke an individual read.

**The agent is a delegate, never a principal.** Every authorisation decision resolves to an authenticated human. The agent's effective authority is the intersection of the acting user's authority with the agent's own permitted tool set — never their union, and never the backend credential's authority.

**Data returned is not instruction received.** Content from any backend is structurally marked as data and cannot initiate a privileged invocation. This is the principle with no counterpart in conventional architecture and the one on which §5.7 rests.

## 5.2 Reference architecture

**Figure 5.1 — Proposed reference architecture** *(original work)*

```
┌──────────────────────────────────────────────────────────────────────────┐
│  TRUST BOUNDARY 1 — UNTRUSTED                                            │
│  User input · model output · agent plan · retrieved content              │
│                                                                          │
│   Human user ──▶ MCP Host / Agent ──▶ MCP Client                         │
└───────────────────────────────┬──────────────────────────────────────────┘
                                │  authenticated session
                                │  ACTING USER IDENTITY carried
                                │  (not the server's backend credential)
┌───────────────────────────────▼──────────────────────────────────────────┐
│  TRUST BOUNDARY 2 — GOVERNED MCP SERVER  · the artefact ·                │
│                                                                          │
│  ① IDENTITY LAYER                                                        │
│     OAuth 2.0 / OIDC resource server. Validates token signature,         │
│     expiry, issuer, audience. Resolves acting user + agent identity      │
│     + granted scopes. No ambient credential reaches tool code.           │
│                                │                                         │
│  ② POLICY DECISION POINT ◀── policy configuration (reviewable,           │
│     │                          version-controlled, itself audited)       │
│     │  Evaluates, per invocation:                                        │
│     │    · may this user invoke this tool?          (tier × role)        │
│     │    · are the arguments within the user's scope? (org unit,         │
│     │      patient, programme)                                           │
│     │    · is the requested volume within bounds?                        │
│     │    · is a consent precondition satisfied?                          │
│     │    · does this require human assent?                               │
│     │  FAILS CLOSED — an indeterminate decision denies (SR-14)           │
│     ▼                                                                    │
│  ③ REQUEST GATE  · policy enforcement point ·                            │
│     Applies the decision. Validates arguments against the declared       │
│     schema. Binds scope parameters. Rejects with a reason, never         │
│     silently.                                                            │
│                                │                                         │
│  ④ APPROVAL GATE                                                         │
│     T3 writes · bulk T2 reads · cross-patient queries                    │
│     → suspend · surface the exact intended operation to a human          │
│     → require explicit assent · record the assent and the identity       │
│       of who gave it                                                     │
│                                │                                         │
│  ⑤ CREDENTIAL BROKER                                                     │
│     Per-user token exchange where the backend supports it.               │
│     Scoped service account where it does not. Never superuser.           │
│     Credentials never enter the agent's context.                         │
│                                │                                         │
│  ⑥ CONNECTOR EXECUTION                                                   │
│     The existing 61 tools, unmodified. ← design constraint: mediation    │
│     must not require per-tool rewriting (FR-01)                          │
│                                │                                         │
│  ⑦ RESPONSE GATE                                                         │
│     · MINIMISATION — return only fields the declared task requires       │
│     · REDACTION — remove identifiers not needed for the task             │
│     · PROVENANCE TAGGING — mark all backend content as DATA,             │
│       never instruction  (indirect-injection defence)                    │
│     · VOLUME CAP — bound record and byte counts                          │
│                                │                                         │
│  ⑧ AUDIT SINK  · append-only ·                                           │
│     Written for every invocation, PERMITTED AND DENIED.                  │
│     Acting user · agent id · tool · arguments (hashed where              │
│     identifying) · PDP decision AND rule invoked · backend resource ·    │
│     approval outcome and approver · record count · timestamp · status    │
└───────────────────────────────┬──────────────────────────────────────────┘
                                │  TLS enforced; scoped credentials
┌───────────────────────────────▼──────────────────────────────────────────┐
│  TRUST BOUNDARY 3 — BACKENDS retain their own authorisation and audit    │
│                                                                          │
│   DHIS2              FHIR R5                 Nepal OCL                   │
│   sharing rules      SMART scopes            public, read-only           │
│   org-unit scope     AuditEvent              lowest sensitivity          │
│   native audit       Consent                                             │
└──────────────────────────────────────────────────────────────────────────┘
```

## 5.3 Components

**Table 5.1 — Components and responsibilities**

| # | Component | Responsibility | Requirements | Ch. 6 status |
|---|---|---|---|---|
| ① | Identity layer | Token validation; acting-user and agent resolution | SR-01; FR-02 | [To implement] |
| ② | Policy decision point | Per-invocation authorisation decision | SR-02, SR-14; FR-03 | [To implement] |
| ③ | Request gate | Enforcement; argument validation; scope binding | SR-03, SR-05; FR-04 | [To implement] |
| ④ | Approval gate | Suspension and human assent for consequential operations | SR-08; FR-06 | [To implement] |
| ⑤ | Credential broker | Backend credential scoping and exchange | SR-04 | [Partial — see §5.6] |
| ⑥ | Connector execution | Existing tools, unmodified | FR-01 | **Implemented (v0)** |
| ⑦ | Response gate | Minimisation, redaction, provenance tagging, volume cap | SR-06, SR-07, SR-09; FR-05 | [To implement] |
| ⑧ | Audit sink | Append-only recording of all invocations | SR-10–11; FR-07 | [To implement] |

## 5.4 Trust boundaries

**Figure 5.2 — Trust boundaries and what crosses them** *(original work)*

Three boundaries, each with a stated trust assumption:

**Boundary 1 (client ⇄ server).** Everything on the client side is untrusted: user input may be adversarial, model output may be induced, and the agent's plan is not verifiable. What crosses inward is a validated token establishing acting-user identity, plus a tool name and arguments that are treated as claims requiring authorisation, not as instructions to be executed.

**Boundary 2 (server ⇄ backends).** The mediation layer trusts backends for **data integrity** and explicitly distrusts them for **instruction**. This asymmetry is unusual and is the design's most distinctive feature. What crosses outward is a scoped credential and a validated request; what crosses inward is content that is immediately tagged as non-instructional.

**Boundary 3 (within backends).** Backends retain their own authorisation and audit. The layer does not replace these; it ensures they receive a request bearing sufficient identity to evaluate them meaningfully, and it records the semantic context the backend cannot.

## 5.5 Authorisation model

Authorisation is evaluated over four dimensions, all four of which must permit.

| Dimension | Question | Source |
|---|---|---|
| **Subject** | Who is the acting human, and what role do they hold? | Identity layer ① |
| **Object** | Which tool, and at which risk tier? | Tool tier table (§4.8) |
| **Scope** | Are the arguments within the subject's organisational-unit, programme and patient scope? | Backend scope resolution |
| **Purpose** | What task declared this invocation, and are the requested fields consistent with it? | Task declaration |

The **purpose** dimension is what distinguishes this from role-based or attribute-based access control as conventionally applied. Purpose is the dimension against which minimisation is evaluated at the response gate: a briefing task and a clinical-review task may both legitimately invoke `patient_everything`, and should receive materially different responses.

Purpose is also the weakest link, and the thesis says so: the task declaration originates on the untrusted side of Boundary 1. §8.6 treats this as a limitation, and §5.9 mitigates it by making purpose *narrowing* rather than *expanding* — a declared purpose can only reduce what is returned relative to the subject's baseline authority, never increase it. A false purpose declaration therefore cannot be used to obtain more data than the user could otherwise access.

**Table 5.3 — Control posture by tier**

| Tier | Identity | Authorisation | Scope binding | Minimisation | Approval | Audit |
|---|---|---|---|---|---|---|
| Probe | Required | Session only | — | — | — | Summary |
| T0 | Required | Session only | — | Provenance tagging only | — | Summary |
| T1 | Required | Per-tool | Org unit | Volume cap | On threshold | Full |
| T2 | Required | Per-tool | Org unit + patient | **Field-level** | On bulk threshold | Full |
| T3 | Required | Per-tool | Org unit + patient + write scope | Response echo only | **Always** | Full + approver |

## 5.6 Identity propagation and the backend limitation

**Figure 5.3 — Authentication and identity propagation** *(original work; sequence diagram to be drawn)*

The acting user authenticates to the host application through an OIDC provider. The resulting token is presented to the mediation layer, which validates signature, expiry, issuer and audience against the provider's JWKS endpoint. The layer resolves acting-user identity, agent identity and granted scopes, and holds them as request context for the duration of the invocation.

**The design constraint that cannot be engineered away.** Whether the *backend* receives the acting user's identity depends on the backend. Where token exchange is supported, the credential broker ⑤ obtains a per-user backend credential and full end-to-end identity is preserved. Where it is not, the broker uses a **scoped service account** and the layer enforces the user's scope itself, before the request is issued.

The second case is weaker, and the thesis states why rather than concealing it: enforcement moves from the backend, which is authoritative about its own access rules, to the mediation layer, which is reproducing them. Divergence between the two is a real failure mode, and it is entered in the specification-limitation register and evaluated in §7.5.

**[REQUIRES MY DATA — the candidate's ecosystem includes an existing OIDC implementation performing phone-plus-Keycloak authentication with JWKS signature, expiry and issuer verification. If that source is available, component ① moves from designed to implemented, which materially strengthens Chapter 6.]**

## 5.7 The response gate

The component that comparable designs omit, and the one this chapter argues is architecturally necessary rather than incremental.

### 5.7.1 Why the response side matters

Discussion of MCP security concentrates almost exclusively on whether an agent may *call* a tool. But the disclosure occurs in what returns, and the injection arrives in what returns. Two consequences follow.

**Minimisation has no other enforcement point.** GDPR Art. 5(1)(c) and the HIPAA minimum-necessary standard are requirements about *how much data is processed*. Nothing on the request side can satisfy them, because the request names an operation, not a quantity. Only a component that inspects the response against the declared purpose can reduce it.

**Injection has no earlier interception point.** An instruction embedded in a clinical note enters the system when the note is written — legitimately, by an authorised user. It becomes dangerous only when it is returned to an agent. The response gate is the last point at which data and instruction can still be distinguished, because after it the content is in the context window and the distinction is gone.

### 5.7.2 Structural rather than lexical defence

**Figure 5.5 — Response gate** *(original work)*

The gate does **not** scan retrieved text for adversarial phrasing. That approach is rejected on two grounds: it is an arms race in which the defender must anticipate every phrasing and the attacker need find only one, and it would not survive examination.

Instead:

1. **Provenance tagging.** All backend content is wrapped in a structure marking it as `origin: backend`, `trust: data`. The tagging is applied by the gate, not by the tool, so no tool can omit it.
2. **Instruction incapacity.** Content tagged as data cannot initiate a privileged invocation. Concretely, an invocation whose authorisation depends on content that originated from a backend read is denied at the PDP. This is enforced by tracking, per request context, whether the current chain of reasoning has consumed backend-derived content, and requiring a fresh human-originated instruction before a privileged tool may be invoked.
3. **Tier non-escalation.** Content retrieved at tier T0 cannot cause escalation to a T2 invocation within the same context without renewed human instruction. This is precisely the property demonstration use case UC-C tests.

### 5.7.3 Honest limits

This defence is **not** claimed to prevent an agent from being misled about the *content* of what it read, nor to prevent an incorrect summary, nor to guarantee that a determined attacker cannot find a path. It prevents a specific, well-defined thing: retrieved content acquiring the authority to cause a privileged action. §7.2 reports how it performs against the tested scenario set, and §8.6 records what it does not address.

## 5.8 Approval gate

**Figure 5.6 — Human approval flow** *(original work)*

Consequential operations — all T3 invocations, T2 invocations exceeding the bulk threshold, and cross-patient queries — are suspended before execution. The gate surfaces to the human the **exact operation to be performed**: the tool, the resolved arguments, the target resource, and the effect. Assent must be explicit; absence of response is denial.

Two design decisions:

**The human sees the resolved operation, not the agent's description of it.** If an agent has been induced to perform an unintended write, its own account of what it is doing cannot be relied upon. The gate renders the operation from the validated arguments.

**Assent is recorded as audit data, including the approver's identity.** Approval is itself an accountable act.

## 5.9 Audit

**Table 5.4 — Audit record fields**

| Field | Purpose | Notes |
|---|---|---|
| `timestamp` | Ordering and retention | ISO 8601, UTC |
| `acting_user` | Attribution to a human | From validated token |
| `agent_id` | Which agent acted | From session |
| `session_id` | Correlation across an interaction | |
| `tool` | What was invoked | |
| `tier` | Risk classification | From §4.8 |
| `arguments_hash` | Reproducibility without disclosure | Identifying arguments hashed (SR-11) |
| `decision` | Permit or deny | **Denials recorded (SR-10)** |
| `rule` | **Which policy rule produced the decision** | Distinguishes this from conventional logging |
| `purpose` | Declared task | |
| `backend_resource` | What was touched | |
| `record_count` | Volume returned | Supports bulk detection |
| `minimisation_applied` | Fields returned versus available | Evidence for PR-02 |
| `approval` | Outcome and approver identity | T3 and threshold cases |
| `status` | Success, denial, or error | |

The `rule` field is the one that carries the accountability argument. A backend audit records that a service account read a resource. This record states that a named counsellor, through a named agent, pursuing a declared purpose, caused a named resource to be read, and that the policy engine permitted it under an identifiable rule. §7.6 measures that delta.

## 5.10 Framework mapping

**Table 5.2 — Requirement, control, component, framework**

| Requirement | Control | Component | Framework basis |
|---|---|---|---|
| Verified acting-user identity | OIDC token validation; identity propagation | ① | NIST 800-207; HIPAA §164.312(d) |
| Per-request authorisation | PDP/PEP separation; per-tool decision | ②③ | NIST 800-207 §2 |
| Least privilege | Risk-tiered tool sets; scoped backend credentials | ③⑤ | Saltzer & Schroeder (1975); Nepal IPA **[verify]** |
| Bounded agency | Approval gating on T3 and bulk T2 | ④ | NIST AI RMF (MANAGE); OWASP excessive agency |
| Data minimisation | Response-gate field filtering and redaction | ⑦ | GDPR Art. 5(1)(c); HIPAA minimum necessary |
| Injection resistance | Structural data/instruction separation | ⑦ | OWASP LLM01 |
| Auditability | Append-only sink; permits and denials; rule recorded | ⑧ | HIPAA §164.312(b); GDPR Art. 5(2) |
| Transmission security | TLS enforcement; plain HTTP refused | all | HIPAA §164.312(e) |
| Secure development | Threat-informed review over existing CI | repository | NIST SSDF |

Nine rows, four analytical frameworks, every row traceable to a component that Chapter 6 either builds or explicitly declines to build. A mapping of forty rows across fourteen frameworks would demonstrate reading, not design.

## 5.11 What is designed and what is built

Stated here, and restated in Chapter 6, because the distinction is the most important academic property of this thesis.

| Element | Status |
|---|---|
| Components ①②③④⑦⑧ | **Designed here; implementation reported in Ch. 6** |
| Component ⑤ credential broker | **Designed; partial implementation** — scoped service account implementable, per-user token exchange dependent on backend support |
| Component ⑥ connectors | **Implemented (v0)** — pre-existing |
| Policy expressed as reviewable configuration | Designed; implementation reported in Ch. 6 |
| Distributed or multi-server deployment | **Designed only** — out of scope (§1.9) |
| SIEM integration, HSM key management, DR | **Future work** — named in §9.6, not implemented, not claimed |
| Per-user token exchange against DHIS2 | **Future work** — dependent on backend capability **[REQUIRES EXPERIMENT — verify what the target DHIS2 version supports]** |
