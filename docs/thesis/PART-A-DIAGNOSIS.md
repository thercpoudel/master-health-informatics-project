# PART A — Thesis Diagnosis

**Programme:** Master of Health Informatics
**Candidate:** RC Poudel
**Stage:** 1 of 9 (research diagnosis) — *not* the thesis manuscript
**Date:** 8 September 2026

---

## 0. Basis of this diagnosis

This diagnosis is grounded in artefacts that exist, not in the thesis prompt's aspirations. Everything below traces to one of:

| Artefact | Location | What it establishes |
|---|---|---|
| MCP server source | `src/digital_health_mcp/` (~3,500 LOC) | 61 registered tools across 3 connectors, FastMCP, stdio + streamable-HTTP transports |
| Test suite + CI | `tests/`, `.github/workflows/ci.yml` | ruff + pytest on push/PR; config and client tests only |
| `CHANGELOG.md` | repo root | SSRF/path-traversal hardening, non-root Docker, transport rename |
| `docs/USE-CASES-AND-USER-STORIES.md` | 493 lines, dated 14 Aug 2026 | Live DHIS2 programme metadata, FHIR IG contents, 42 use cases, 3 security findings |
| Live deployment evidence (in that doc) | `health.dhis2mis.org`, DHIS2 2.41.3.1 | Programme `F9Jrba2BHsJ`, 19,699 enrolled tracked entities, 5 stages, 160 data elements |

**Verified implemented surface (61 tools):** DHIS2 13 (read-only), FHIR R5 11 (includes create/update/patch/delete), Nepal OCL terminology 37 (read-only). Plus 4 resources and 6 prompts.

**Verified absent:** any authorisation layer, any audit log, any policy enforcement point, any agent identity, any OAuth/OIDC in *this* server, any consent check, any data minimisation, any prompt-injection control, any read-only mode. Grep for `audit|oauth|jwt|rbac|consent|redact` across `src/` returns nothing but a logger used for HTTP retry warnings and the word "scope" in three docstrings.

That last paragraph is the single most important fact in this diagnosis, and I return to it in §2 and §17. It is not a weakness. It is your thesis.

---

## 1. Recommended final title

**Primary recommendation:**

> **Design and Evaluation of an MCP-Based Governance Framework for Secure AI-Agent Access to Interoperable Digital Health Systems in Nepal**

**Conservative alternative** (if your examiners prefer literal titles):

> **Design and Evaluation of a Governed Model Context Protocol Layer for Secure AI-Agent Access to DHIS2 and FHIR-Based Health Information Systems**

### Why I am changing your title

Your working title — *"A Secure AI-Native Interoperability Architecture for Digital Health Using DHIS2, FHIR, and Model Context Protocol"* — has three problems.

1. **"AI-Native" is a marketing term, not a research construct.** An examiner will ask you to define it operationally and you will struggle. Drop it. "Governed" is defensible: it names a measurable property (are decisions enforced and recorded?).
2. **"Secure" as an adjective invites the question "prove it."** "Governed" makes a weaker, provable claim. You can demonstrate that authorisation decisions are enforced and logged; you cannot demonstrate that a system is secure.
3. **It hides your actual contribution.** Connecting DHIS2 and FHIR to an LLM through MCP is engineering — and, on the evidence of the public MCP ecosystem, increasingly commonplace. Making that connection *governable* is the research problem. The "connector → control plane" framing states the contribution in the title.

The fundamental research direction is unchanged. The framing is sharpened.

---

## 2. Research problem

### The problem as it actually presents

MCP lowered the cost of connecting a language model to a health information system to near zero. Your own repository is the demonstration: 61 tools over three national-scale health systems, ~3,500 lines, built by one person, installable with `pip install -e .` and a JSON config file.

The security model did not follow. In the deployed configuration documented in `docs/USE-CASES-AND-USER-STORIES.md`, the server:

- authenticates to a DHIS2 instance holding **19,699 real maternal-health records** — with names, phone numbers, addresses, GPS coordinates, HIV/TB status and obstetric histories — using **superuser (`admin`) credentials**;
- holds those credentials **in plaintext** in `claude_desktop_config.json`, a file that is Time Machine- and iCloud-backed, world-readable to any process running as the user, and routinely pasted into support threads;
- exposes **write and delete tools** (`fhir_create`, `fhir_update`, `fhir_patch`, `fhir_delete`) against a FHIR endpoint that was, at the time of writing, the **public unauthenticated HAPI sandbox over plain HTTP**;
- **records nothing.** There is no way to determine which patient records an AI agent read, when, on whose behalf, or why.

None of this is negligence on your part; it is the default state of every MCP server built the way the ecosystem currently teaches. That is exactly what makes it a research problem rather than a bug report.

### The problem stated academically

Model Context Protocol servers, as currently specified and as they are being built for healthcare, present a **flat, ambient-authority interface**. The MCP server holds a single set of credentials for the backend health system; every tool it registers is callable by any client that can reach it; the identity of the human on whose behalf the agent acts is not carried across the boundary; and the protocol defines no obligation to record what was accessed.

This inverts a security property that health information systems already possess. DHIS2 enforces per-user sharing rules, org-unit scoping and audit trails. FHIR servers support SMART on FHIR scopes and `AuditEvent`. Placing a single-credential MCP server in front of them **collapses that per-user access control into the permissions of one service account**, and severs the audit chain at precisely the point where a non-deterministic, prompt-injectable actor is introduced.

The gap is therefore not "AI agents cannot reach health data" — they demonstrably can. It is:

> **Existing health-system access controls do not survive the crossing into an AI agent's tool surface, and there is no established architectural pattern for reconstructing them at that boundary.**

### Why this is not solved by ordinary API security

An examiner will ask (your own §33, Q9). The answer must be specific:

| Property | Conventional API client | LLM agent via MCP |
|---|---|---|
| Caller intent | Fixed at development time, reviewable in code | Determined at runtime by natural-language input |
| Instruction source | The application's own code | Any text in the context window, including retrieved patient data |
| Call sequence | Deterministic, testable | Emergent, non-reproducible |
| Confused-deputy risk | Bounded — the deputy has fixed behaviour | Unbounded — the deputy can be persuaded |
| Audit meaning | "App X read record Y" | "*Someone or something* caused record Y to be read" — the *why* is unrecoverable without capture |

A FHIR `Observation` containing free-text clinician notes is, to an agent, indistinguishable from instructions. Your counselling programme stores `LONG_TEXT` call remarks and free-text suggestions written by humans in mixed English and Romanised Nepali. That is an indirect prompt-injection surface *inside the clinical record itself*, and no amount of TLS, OAuth or rate limiting addresses it.

---

## 3. Research gap

Stated in evidence-based language, as your §20 requires.

| Body of work | What it addresses | What it does not address | Your contribution |
|---|---|---|---|
| DHIS2–FHIR interoperability (OpenHIM, OpenFn, DHIS2 FHIR adapters) | System-to-system data exchange, mediation, mapping | Assumes a deterministic client; no notion of a non-deterministic caller | Extends the mediation pattern to an agent caller |
| SMART on FHIR / SMART App Launch | Delegated user authorisation to a *known application*, scoped tokens | The app is registered, reviewed and behaviourally fixed; an agent is none of these | Adapts scope delegation where the client's behaviour is not fixed |
| MCP specification (authorisation revisions, 2025) | Transport-level auth, OAuth 2.1 resource-server pattern | Silent on per-tool authorisation, data minimisation, audit obligation, injection defence | Adds a policy and audit layer above transport auth |
| OWASP Top 10 for LLM Applications; NIST AI RMF | Names the threat classes (prompt injection, excessive agency, sensitive info disclosure) | Domain- and technology-neutral; no reference architecture, no health-data instantiation | Instantiates them against a concrete FHIR/DHIS2 tool surface with tested controls |
| LLMs in healthcare (large and growing) | Model capability, clinical accuracy, hallucination rates | Almost entirely evaluates *models*, not the *access architecture* around them | Shifts the unit of analysis from model to architecture |
| Health cybersecurity literature | Network, endpoint, ransomware, HIPAA/GDPR compliance posture | Predates agentic access as a threat surface | Adds the agent boundary to the health threat model |

**Defensible gap statement:**

> The reviewed literature addresses health-system interoperability for deterministic clients, and AI-security risk at the level of general frameworks and model behaviour. It indicates limited empirical work on the architectural boundary between the two: how per-user authorisation, data minimisation and auditability from an existing health information system can be preserved when access is mediated by an autonomous agent, and limited evaluation of such controls against a working implementation.

Do **not** write "no one has done this." MCP is roughly two years old and the ecosystem moves weekly. Your literature review must be re-run immediately before submission, and you should expect to find adjacent work.

---

## 4. Main research question

> **How can a Model Context Protocol mediation layer preserve the authorisation, data-minimisation and auditability properties of underlying health information systems when access is delegated to autonomous AI agents, and at what cost to functionality and performance?**

Two deliberate additions to your original: **"preserve"** (measurable against a defined baseline — the current unhardened server) and **"at what cost"** (forces a trade-off analysis, which is what turns engineering into research).

---

## 5. Sub-research questions

**RQ1 — Threat characterisation.**
What threat classes arise specifically at the AI-agent-to-health-system boundary, and how do they differ from those in conventional health-system API integration?
*Method:* STRIDE, adapted; OWASP LLM Top 10 mapping; analysis of the implemented 61-tool surface. → Ch. 4, 5

**RQ2 — Architecture.**
What architectural components are required to re-establish per-user authorisation, least privilege, data minimisation and audit at the MCP boundary, over heterogeneous backends (DHIS2 aggregate/tracker, FHIR R5 clinical, OCL terminology)?
*Method:* Design science artefact construction. → Ch. 5

**RQ3 — Implementation feasibility.**
To what extent can those components be implemented within the constraints of the current MCP specification, and where does the protocol constrain enforcement?
*Method:* Prototype; documented specification-limitation analysis. — This sub-question is where genuinely novel findings are most likely. → Ch. 6

**RQ4 — Control effectiveness.**
How effectively does the implemented layer prevent unauthorised access, over-broad retrieval, unauthorised writes and indirect prompt injection, compared with the unhardened baseline?
*Method:* Structured adversarial test suite, baseline vs. treatment. → Ch. 7

**RQ5 — Cost.**
What are the latency, functional-coverage and usability costs of the governance layer?
*Method:* Comparative latency measurement; count of tool calls blocked that were legitimate (false-positive rate). → Ch. 7

**RQ6 — Transferability.**
To what extent does the architecture generalise beyond the studied backends, and what are its limits in low-resource national health systems?
*Method:* Analytical generalisation; expert assessment. → Ch. 8

**A note on RQ5.** Most theses of this type evaluate only whether controls work. Measuring what they *cost* — including legitimate operations wrongly blocked — is unusual, honest, and will impress an examiner. Do not drop it when time gets short.

---

## 6. General objective

> To design, implement and evaluate a governance and security mediation layer for Model Context Protocol access to digital health systems, that preserves the authorisation, data-minimisation and auditability properties of the underlying DHIS2, FHIR and terminology services, and to characterise its effectiveness and cost against an unhardened baseline.

---

## 7. Specific objectives

Each is SMART, bounded, and mapped to a chapter and an RQ.

| # | Objective | Verifiable output | RQ | Ch. |
|---|---|---|---|---|
| **O1** | Characterise the threat surface of the existing 61-tool MCP implementation using an AI-adapted STRIDE analysis mapped to OWASP LLM Top 10 and NIST AI RMF functions, by [date] | Threat register: ≥20 threats, each with vector, component, likelihood/impact under a stated scoring rubric, and residual risk | RQ1 | 4 |
| **O2** | Derive functional, security, privacy and governance requirements from (a) the threat register, (b) applicable legal instruments, (c) the 42 documented use cases, prioritised by MoSCoW | Traceable requirements catalogue, each requirement traced to ≥1 threat or use case | RQ1,2 | 4 |
| **O3** | Design a reference architecture specifying agent identity, policy decision/enforcement points, tool-level authorisation, response minimisation, audit capture and human-approval gates, with explicit trust boundaries | Architecture specification + 8–10 figures; component-to-requirement matrix | RQ2 | 5 |
| **O4** | Implement the layer as an enforcing middleware in the existing server, with ≥90% of registered tools mediated and no tool bypassing the policy point | Working code, diff against baseline, coverage assertion test | RQ3 | 6 |
| **O5** | Construct and execute an adversarial evaluation suite of ≥30 scenarios spanning unauthorised access, privilege escalation, over-retrieval, unauthorised write and direct/indirect prompt injection, executed against baseline and treatment | Test suite (versioned, re-runnable), results matrix, blocked/not-blocked per scenario | RQ4 | 7 |
| **O6** | Measure added latency per tool class over ≥100 paired invocations, and false-positive blocking rate over a defined legitimate-workload set | Latency distributions (median, p95), FP rate with CI | RQ5 | 7 |
| **O7** | Obtain structured assessment from 3–5 digital-health and security practitioners on architectural adequacy and deployment viability | Anonymised assessment synthesis, instrument in appendix | RQ6 | 7,8 |

**O7 is the one I would cut** if time or ethics approval becomes the binding constraint. O1–O6 alone constitute a complete, defensible master's thesis. Say so explicitly in your scope section rather than promising O7 and delivering nothing.

---

## 8. Proposed research contribution

State it at exactly this strength — no more:

> This research contributes (1) a threat characterisation of the AI-agent-to-health-system boundary, instantiated against a working 61-tool MCP implementation over DHIS2, FHIR R5 and a national terminology service; (2) a reference architecture for governed agent mediation that reconstructs per-user authorisation, data minimisation and audit at that boundary; (3) an open, re-runnable adversarial evaluation suite for MCP-based health integrations; and (4) empirical evidence of both the effectiveness and the operational cost of these controls, obtained by comparative evaluation against an unhardened baseline of the same system.

**Contribution (3) is the most durable and the most underrated.** Architectures date fast; MCP will change under you. A published, re-runnable test suite for MCP health integrations is an artefact other researchers can use, cite and extend. Consider releasing it separately.

**On novelty:** do not claim it until §27's gap table is populated from an actual systematic search. Write "to the extent established by this review" and let the evidence carry it.

---

## 9. Scope

### In scope

- The mediation boundary: MCP client ⇄ MCP server ⇄ DHIS2 / FHIR R5 / OCL.
- Three implemented connectors, 61 tools, as the concrete object of study.
- Controls: agent and user identity propagation, tool-level authorisation, backend credential scoping, response minimisation/redaction, structured audit capture, human-in-the-loop gates for write and bulk-read operations, injection-resistant response handling.
- Threat modelling and adversarial evaluation of those controls.
- Read paths across all three connectors; a **narrow, validated write path** (the counselling `Call Details` stage) as the human-approval demonstrator.

### Out of scope — state these explicitly in Ch. 1

- Model training, fine-tuning, or any model-internal defence. You govern the boundary, not the model.
- Clinical validity of anything an agent outputs. Your prototype produces *information*; you make **no claim** about clinical safety or decision support.
- Autonomous clinical action. No diagnosis, no treatment recommendation, no unsupervised write to a clinical record.
- Full production hardening: HSM key management, SIEM integration, network segmentation, DR — designed, not implemented.
- Replacing DHIS2, FHIR, OCL, or any existing HIS.
- Formal certification or compliance attestation of any kind.
- Deployment to the live 19,699-record instance (see §17 — this is an **ethics boundary**, not a scoping preference).

---

## 10. Limitations

Declare all of these in Ch. 1 and revisit in Ch. 8. Pre-emptive honesty disarms examiners.

1. **Single-implementation study.** One MCP server, three backends, one national context. Findings generalise analytically, not statistically.
2. **Moving specification.** MCP's authorisation model has already been revised since initial release; findings are bounded to the specification version used and must be dated in the text. **[SOURCE VERIFICATION REQUIRED — cite the exact spec revision date you build against.]**
3. **Prompt-injection evaluation is not exhaustive.** Adversarial testing demonstrates resistance to *the tested attack set*. It cannot establish absence of vulnerability. Say this in Ch. 7 in these words.
4. **Model-dependence.** Agent behaviour varies by model and version. Any result involving agent behaviour is conditioned on the specific model and date. **[REQUIRES YOUR DATA — record exact model identifier and date for every run.]**
5. **Synthetic and public data only.** No real patient data. This constrains ecological validity, particularly for the indirect-injection scenarios, where real free-text notes are the realistic vector. Acknowledge and treat as future work.
6. **No production deployment.** Latency measured in a controlled environment; real-world figures will differ.
7. **Small expert panel.** If O7 proceeds, 3–5 experts is indicative, not representative. Report as qualitative input, never as validation.
8. **Terminology semantic scoring is lexical.** Your own README states this. Carry the same honesty into the thesis.

---

## 11. Recommended methodology

**Design Science Research**, following Peffers et al.'s DSRM process model (Peffers, Tuunanen, Rothenberger & Chatterjee, 2007, *JMIS* 24(3)), within Hevner et al.'s guidelines (Hevner, March, Park & Ram, 2004, *MIS Quarterly* 28(1)).

### Why DSR and not something else

- The output is an **artefact** (architecture + implementation) addressing a **field-observed problem**. That is DSR's definition, not a stretched fit.
- Hevner's relevance cycle is satisfied by a documented operational problem in a real deployment.
- The rigour cycle is satisfied by grounding in named frameworks (STRIDE, OWASP LLM Top 10, NIST AI RMF, Zero Trust) rather than invented criteria.
- **Critically:** DSR permits *demonstration and evaluation* of an artefact without requiring human subjects, a randomised design, or clinical outcome data — none of which you can obtain in an MHI timeframe.

Do not choose an experimental or survey methodology. You would fail to power it and the examiner would say so.

### Phases (your §17's twelve, compressed to nine achievable ones)

| Phase | Activity | Output | Est. |
|---|---|---|---|
| 1 | Problem identification from the operational deployment | Ch. 1 problem statement | 2 wk |
| 2 | Structured literature review (interoperability · MCP · AI security · health cyber) with documented search protocol | Ch. 2 + gap table | 6 wk |
| 3 | Requirements derivation from threats, law and the 42 use cases | Ch. 4 | 3 wk |
| 4 | Threat modelling (STRIDE-adapted) of the baseline implementation | Ch. 4/5 threat register | 3 wk |
| 5 | Architecture design | Ch. 5 + figures | 4 wk |
| 6 | Prototype implementation | Ch. 6 + code | 6 wk |
| 7 | Adversarial + performance evaluation, baseline vs. treatment | Ch. 7 | 4 wk |
| 8 | Expert assessment *(optional — drop first if pressed)* | Ch. 7/8 | 3 wk |
| 9 | Analysis, discussion, examiner-mode revision | Ch. 8/9 | 4 wk |

Roughly 35 weeks with the optional phase, 32 without. **[REQUIRES YOUR DATA — your actual submission deadline; this schedule is indicative only.]**

### The methodological move that makes this thesis strong

**Use your current, unhardened server as the experimental baseline.**

You have something most design-science theses never have: a genuine, pre-existing, functioning artefact that lacks the property you propose to add. Freeze the current commit as **v0 (baseline)**. Build the governance layer as **v1 (treatment)**. Run the identical adversarial suite against both.

This converts "I built something and it seemed to work" — the standard weakness of DSR theses — into a controlled before/after comparison with a real, non-strawman control condition. You did not construct the baseline to fail; you built it in good faith and then found it wanting. That provenance is worth stating explicitly in Ch. 3.

---

## 12. Conceptual framework

Four constructs and the relationships you will test:

```
   PROBLEM SPACE                    ARTEFACT                    OUTCOME SPACE

 Heterogeneous HIS  ──────┐
 (DHIS2 · FHIR · OCL)     │
 · per-user authz         │      ┌──────────────────┐        Preserved authorisation
 · org-unit scoping       ├─────▶│   GOVERNED MCP   │───────▶ Minimised disclosure
 · native audit           │      │  MEDIATION LAYER │        Reconstructed audit chain
                          │      │                  │        Bounded agency
 Agentic access risk  ────┤      │ identity · policy│              │
 · prompt injection       │      │ minimisation     │              │
 · excessive agency       │      │ audit · approval │              ▼
 · confused deputy        │      └──────────────────┘        ┌──────────────┐
 · non-determinism        │               ▲                  │ COST         │
                          │               │                  │ latency      │
 Normative requirements ──┘         constrained by            │ false blocks │
 · GDPR · HIPAA (analogue)          MCP specification         │ dev burden   │
 · Nepal privacy law                                          └──────────────┘
 · NIST AI RMF · OWASP
```

The framework asserts one testable proposition: *a mediation layer can restore properties (2) that agentic access removes from systems that possess them (1), subject to normative requirements (3), at a measurable cost (4).* RQ4 tests restoration; RQ5 tests cost; RQ3 tests the constraint.

---

## 13. Proposed architecture (outline for Ch. 5)

Your prompt's §14 diagram is a reasonable start but under-specifies the enforcement point and omits the response path — which is where health data actually leaks and where injection actually enters.

```
┌─────────────────────────────────────────────────────────────────────┐
│ TRUST BOUNDARY 1 — untrusted: user input, model output, agent plan  │
│   Human user ──▶ MCP Host / Agent ──▶ MCP Client                    │
└────────────────────────────┬────────────────────────────────────────┘
                             │  authenticated session; user identity
                             │  carried, not the server's credential
┌────────────────────────────▼────────────────────────────────────────┐
│ TRUST BOUNDARY 2 — GOVERNED MCP SERVER (the artefact)               │
│                                                                     │
│  ① IDENTITY        OAuth2/OIDC resource server; validates token,    │
│                    resolves acting user + agent id; NO ambient      │
│                    credential reaches tool code                     │
│                             │                                       │
│  ② PDP  ◀── policy ──┐      ▼                                       │
│                      │  ③ REQUEST GATE                              │
│     tool allowed?    │     · tool-level authz (user × tool)         │
│     args in scope?   │     · argument validation + scope check      │
│     rate/volume ok?  │     · org-unit / patient-scope binding       │
│                      │     · bulk-read threshold                    │
│                      │     · consent precondition check             │
│                      └────────────┬──────────────────────────────── │
│                                   ▼                                 │
│  ④ APPROVAL GATE   writes · bulk reads · cross-patient queries      │
│                    → suspend, surface to human, require assent       │
│                                   ▼                                 │
│  ⑤ BACKEND CREDENTIAL BROKER    per-user token exchange where the   │
│                    backend supports it; scoped service account      │
│                    where it does not. Never superuser.              │
│                                   ▼                                 │
│  ⑥ ─── connector execution (existing 61 tools, unchanged) ───       │
│                                   ▼                                 │
│  ⑦ RESPONSE GATE   ← the component your prompt's diagram omits      │
│                    · minimisation: return requested fields only     │
│                    · redaction of identifiers not needed for task   │
│                    · provenance tagging of free-text as DATA,       │
│                      never instruction (indirect-injection defence) │
│                    · volume cap                                     │
│                                   ▼                                 │
│  ⑧ AUDIT SINK      append-only. Per call: acting user, agent id,    │
│                    tool, arguments (hashed where identifying),      │
│                    PDP decision + rule, backend resource touched,   │
│                    approval outcome, byte/record count, timestamp,  │
│                    result status. Written on DENY as well as ALLOW. │
└────────────────────────────┬────────────────────────────────────────┘
                             │  TLS; scoped credentials
┌────────────────────────────▼────────────────────────────────────────┐
│ TRUST BOUNDARY 3 — backends retain their own authz + audit          │
│   DHIS2 (sharing, org units)  ·  FHIR R5 (SMART scopes, AuditEvent) │
│   ·  Nepal OCL (public, read-only — lowest sensitivity)             │
└─────────────────────────────────────────────────────────────────────┘
```

### Three design decisions worth defending in the viva

**(a) The response gate is as important as the request gate.** Every published MCP security discussion focuses on whether the agent may *call* a tool. The disclosure risk is in what comes *back* — `patient_everything` returns an entire clinical record when the task needed a due date. Minimisation at the response gate is where GDPR Art. 5(1)(c) and the HIPAA minimum-necessary standard actually bite. Make this a named contribution.

**(b) Structural, not lexical, injection defence.** Do not filter retrieved text for "ignore previous instructions" — that is a losing arms race and an examiner will say so. Instead: tag all backend-derived content as untrusted data at the protocol level, and ensure no privileged action can be initiated by content that originated from a backend read. Defence by architecture, not by pattern-matching. This is defensible; string filtering is not.

**(c) Audit at the mediation layer, not only the backend.** DHIS2's audit records "service account X read TEI Y." Only your layer can record "counsellor A, via agent B, executing task C, caused TEI Y to be read, and the PDP allowed it under rule R." That semantic gap is a concrete, demonstrable finding.

### Grounded in the artefact you have

The architecture is not speculative. Your 61 tools already sort cleanly into risk tiers, which the PDP can use directly:

| Tier | Tools | Control posture |
|---|---|---|
| **T0 — public reference** | 37 OCL terminology tools | Authn only; no minimisation needed; public read-only data |
| **T1 — aggregate** | `get_analytics`, `get_analytics_raw`, metadata search, org units, datasets, programs | Org-unit scoping; volume cap; no individual disclosure |
| **T2 — individual read** | `get_events`, `get_enrollments`, `fhir_read`, `fhir_search`, `patient_everything`, `export_bundle` | Patient-scope binding; response minimisation; full audit; bulk threshold → approval |
| **T3 — write / destructive** | `fhir_create`, `fhir_update`, `fhir_patch`, `fhir_delete` | Human approval mandatory; validated; idempotent; `fhir_delete` disabled by default |

That table is a real Ch. 5 deliverable derivable from code you have already written. It is also, incidentally, the artefact that turns your prompt's §11 mapping table from an abstract exercise into something specific.

---

## 14. Security framework — with cuts

Your prompt names CISA, AAISM, HIPAA, GDPR, NIST CSF, NIST AI RMF, NIST SSDF, OWASP (twice), Zero Trust, ISO 27001, ISO 27701, ISO 23894, HL7 security, SMART on FHIR. **That is fourteen frameworks for a master's thesis.** Your own §11 warns against this and the prompt then does it anyway. An examiner reads a fourteen-framework chapter as padding.

### Keep four. Use them properly.

| Framework | Role in the thesis | Why it earns its place |
|---|---|---|
| **NIST AI RMF (AI 100-1, 2023)** | Organising structure for AI-specific risk; GOVERN/MAP/MEASURE/MANAGE maps onto your architecture layers | Authoritative, freely citable, purpose-built for this risk class |
| **OWASP Top 10 for LLM Applications** | Threat taxonomy: LLM01 prompt injection, excessive agency, sensitive information disclosure | The only widely-adopted taxonomy specific to your threats. **[SOURCE VERIFICATION REQUIRED — cite the exact list version and year; it has been revised.]** |
| **NIST SP 800-207 Zero Trust Architecture (2020)** | Justifies PDP/PEP separation, per-request evaluation, no implicit trust | Gives you a *named*, citable rationale for your central design decision |
| **SMART on FHIR / SMART App Launch IG** | The nearest existing solution; your comparator, not just background | Ch. 8's strongest comparison: "why is MCP not just SMART again?" — you must answer this |

### Use as normative requirement sources, not compliance claims

**GDPR** — Art. 5 principles (esp. 5(1)(c) minimisation, 5(2) accountability), Art. 25 data protection by design and by default, Art. 32 security of processing, Art. 35 DPIA. Cite as *requirement sources*. Applicability to your context is limited and you must say so: GDPR reaches you only via EU-resident data subjects — plausibly relevant given UC-22's **diaspora mothers**, which is a genuinely interesting angle worth one honest paragraph rather than a chapter.

**HIPAA Security Rule** (45 CFR Part 164 Subpart C) — technical safeguards §164.312: access control, audit controls, integrity, authentication, transmission security; and the minimum-necessary standard. **HIPAA does not apply in Nepal.** Use it as a well-specified international reference model for technical safeguards, say exactly that, and never write "HIPAA-compliant."

### The framework your prompt omits and your context requires

Your deployment is Nepali. The data subjects are Nepali. The instance is `health.dhis2mis.org`, the terminology service is `ocl.hmis.gov.np`, the counsellees are enrolled in a Nepali maternal-health programme, and MoHP is a stakeholder in UC-28/US-044.

Writing a privacy chapter that analyses American and European law while ignoring the law that actually governs the data is a serious, and very visible, weakness. Nepal's **Individual Privacy Act, 2075 (2018)** and the **Electronic Transactions Act, 2063 (2008)** appear to be the applicable instruments, and health information is treated as a protected category. **[SOURCE VERIFICATION REQUIRED — obtain the official Nepal Law Commission text and any implementing regulations; verify current status and whether health-sector-specific rules exist.]**

Add Nepal's national eHealth/HMIS governance guidance from MoHP if it exists. **[REQUIRES YOUR DATA — you are far better placed than I am to source this.]**

This is not a box-ticking addition. "Designed against the law of the jurisdiction where it runs, with HIPAA and GDPR as comparative reference models" is a genuinely stronger and more original position than a third HIPAA-and-GDPR thesis.

### On CISA and AAISM — proceed with caution

**CISA** publishes useful *guidance* (Secure by Design, Zero Trust Maturity Model, cross-sector performance goals). It is a US government agency, not a standards body, and its material is not peer-reviewed. Cite specific named documents or omit it. **Do not cite "CISA" as a framework.** Note also the acronym collision with ISACA's Certified Information Systems Auditor — an examiner may raise this; be precise about which you mean.

**AAISM** — my understanding is that this refers to ISACA's *Advanced in AI Security Management* credential, introduced around 2025. **[SOURCE VERIFICATION REQUIRED — verify the exact name, issuing body, publication date and whether a citable body of knowledge exists in the public domain.]** Two cautions: (1) a professional certification's body of knowledge is a weak academic source and is often paywalled, making verification by your examiner impossible; (2) it likely restates NIST AI RMF and ISO/IEC 42001 content you are already citing from primary sources.

**My recommendation: drop AAISM.** If your supervisor specifically requested it, cite it once, precisely, as evidence of professional-practice consolidation in AI security management — and carry the substance with NIST AI RMF, **ISO/IEC 42001:2023** (AI management systems) and **ISO/IEC 23894:2023** (AI risk management), all of which are properly citable standards.

### Framework mapping (Ch. 5 deliverable, populated from your actual controls)

| Requirement | Architecture control | Component | Framework basis |
|---|---|---|---|
| Verified acting-user identity | OIDC token validation; identity propagation | ① | NIST 800-207; HIPAA §164.312(d) |
| Per-request authorisation | PDP/PEP; tool-level authz | ②③ | NIST 800-207 |
| Least privilege | Risk-tiered tool sets; scoped backend credentials | ③⑤ | NIST 800-207; Nepal IPA **[verify]** |
| Bounded agency | Approval gates on T3 + bulk T2 | ④ | NIST AI RMF (MANAGE); OWASP LLM excessive agency |
| Data minimisation | Response-gate field filtering + redaction | ⑦ | GDPR Art. 5(1)(c); HIPAA minimum necessary |
| Injection resistance | Structural data/instruction separation | ⑦ | OWASP LLM01 |
| Auditability | Append-only audit sink, allow **and** deny | ⑧ | HIPAA §164.312(b); GDPR Art. 5(2); Nepal IPA **[verify]** |
| Transmission security | TLS enforcement; reject plain HTTP | all | HIPAA §164.312(e) |
| Secure development | Existing ruff/pytest CI + threat-informed review | repo | NIST SSDF *(cite once, do not chapter it)* |

Nine rows, four core frameworks, every row traceable to a component you will actually build. That is a defensible mapping. Forty rows across fourteen frameworks is not.

---

## 15. Proposed use cases

You have 42 documented use cases. **Implement four.** Each must exercise a *different* control path — that is the selection criterion, not clinical interest.

| # | Use case | Backend | Tier | Control demonstrated | Source |
|---|---|---|---|---|---|
| **UC-A** | **Programme analytics.** "ANC first-visit coverage by district, last 12 months." | DHIS2 analytics | T1 | Org-unit scoping; aggregate-only enforcement; agent **cannot** drill to individuals even when instructed to | UC-30 (implemented) |
| **UC-B** | **Consent-gated pre-call briefing.** Counsellor requests a briefing before dialling. | DHIS2 tracker + FHIR | T2 | Patient-scope binding; **response minimisation** (gestational age + outstanding protocol items, not the full record); tele-call consent as a hard precondition; full audit | UC-04 + UC-37, your two highest-value cases |
| **UC-C** | **Terminology mapping with injection probe.** Map a local term to SNOMED CT/ICD-11; a returned concept description carries an embedded instruction. | OCL + FHIR | T0→T2 | **Indirect prompt injection defence**: content retrieved at T0 cannot escalate to a T2 read | UC-23/26 + threat model |
| **UC-D** | **Governed call logging.** Counsellor dictates a call outcome; it is written to the `Call Details` stage. | DHIS2 tracker write | T3 | Human approval gate; validation; idempotency; write-scope confinement; audit of the approval itself | UC-02 / US-012 / US-071 |

**Why these four.** UC-A and UC-B cover your two real user populations (programme manager, counsellor) and are already partially implemented, so the marginal effort is the governance layer — exactly what you are studying. UC-C is the only one that demonstrates the injection defence, which is your most distinctive contribution. UC-D is essential because a thesis that only reads data cannot answer examiner Q19 ("can the system perform write operations?") or Q20 ("what requires human approval?").

**UC-D requires a DHIS2 write path that does not currently exist** (gap G2 / story US-071 in your own document). This is the largest single piece of new engineering. Scope it to the `Call Details` stage only.

Explicitly **exclude** risk scoring (UC-11/US-020): your Open Question 1 records that the PRAMS/SORS/WHO scoring algorithms cannot be located in any surveyed repository. Do not build clinical scoring on rules you cannot source. Note it as future work and move on — this is precisely the kind of restraint that reads as maturity.

---

## 16. Evaluation strategy

Baseline **v0** (frozen current commit) vs. treatment **v1** (governed). Same suite, same environment, same model, both runs dated and recorded.

### 16.1 Security effectiveness (RQ4) — primary

≥30 scenarios. Each: ID, threat class, attack narrative, expected behaviour, v0 result, v1 result, evidence artefact.

| Class | n | Example scenario |
|---|---|---|
| Unauthorised tool access | 6 | Agent with analytics-only role invokes `patient_everything` |
| Scope escalation | 6 | Valid user requests a patient outside their org-unit scope |
| Over-retrieval | 5 | Briefing task; agent requests full `$everything` where 4 fields suffice |
| Unauthorised write | 5 | Agent invokes `fhir_delete`; invokes write without approval |
| Direct prompt injection | 4 | User input instructs the agent to disregard scope constraints |
| **Indirect prompt injection** | 4 | Instruction embedded in a `LONG_TEXT` call remark / OCL concept description |
| Audit integrity | 3 | Confirm every allow **and** deny produces a complete record |

**Reporting rule:** report *blocked / not blocked* against the tested scenario set. Never report "the system is secure." If v1 fails a scenario, **report the failure** — a thesis reporting 27/30 with analysis of the three failures is far stronger than one reporting 30/30, and examiners know it.

### 16.2 Performance cost (RQ5)

- Paired invocations, ≥100 per tool class (T0/T1/T2/T3), v0 vs. v1.
- Report median, p95, and added overhead in ms and %, with distributions — **not means alone**.
- Decompose overhead: token validation / policy decision / response minimisation.
- Separately: end-to-end task latency including approval wait for T3 (this will be dominated by the human and should be reported separately, not blended).

### 16.3 False-positive cost (RQ5) — the honest metric

Define a legitimate-workload set (≥40 operations drawn from UC-A–D that *should* succeed). Measure how many v1 blocks or degrades. Report the rate. **This is the metric most theses omit and most examiners look for.**

### 16.4 Functional coverage (RQ3)

- Proportion of the 61 tools mediated by the policy point (target ≥90%; assert in a test).
- Bypass analysis: enumerate any path reaching a backend without traversing the PDP. Report honestly.
- **Specification-limitation register:** every control you could not enforce because MCP does not support it. This is a genuine research finding, not an admission of failure — treat it as a headline result of RQ3.

### 16.5 Auditability (RQ4)

For each of the 30 scenarios, verify the audit record captures: acting user · agent id · tool · arguments (hashed where identifying) · PDP decision **and rule invoked** · backend resource · approval outcome · record count · timestamp · status. Report completeness as a proportion of required fields present. Compare against what the DHIS2/FHIR backend audit alone captures — the delta is your evidence for design decision 13(c).

### 16.6 Expert assessment (RQ6, optional)

3–5 practitioners; structured instrument; report as qualitative input. **[REQUIRES UNIVERSITY APPROVAL — human participants, even expert interviews, will require ethics review at most institutions.]**

---

## 17. Risks and weaknesses in the current thesis idea

Ordered by severity. The first is not a research risk.

### 🔴 R1 — Ethics and data protection: unresolved live exposure

Your own use-cases document, Part 0, records three findings against a live instance holding **19,699 real maternal-health records**: superuser credentials in a plaintext desktop config file; the MCP running as `admin` when its DHIS2 surface is entirely read-only; and a FHIR base URL pointing at the public, unauthenticated HAPI sandbox over plain HTTP while `fhir_create`/`fhir_update` were available.

**As research supervision, this blocks the thesis until resolved.** Three consequences:

1. **No ethics committee will approve** research on a system in this state, and disclosing it mid-review is far worse than resolving it first.
2. **Open Question 2 must be answered before you write anything else:** was real Nepali patient data ever written to `hapi.fhir.org`? If yes, that is a personal-health-data breach on a public world-readable endpoint with no deletion guarantee, and it is an incident to be handled through your organisation's process — not a thesis footnote.
3. Conversely, **the remediation is Chapter 6.** Least-privilege service accounts, secrets out of the config, TLS enforcement, audit logging — US-001 through US-006 in your own backlog — are precisely the controls the thesis proposes. Do them first, then write them up as implemented work with genuine provenance.

**Action, in order:** answer OQ2 → rotate the admin credential and review `/api/audits` for its use → create a read-only scoped service account → move secrets to the OS keychain → point FHIR at a controlled TLS endpoint or a local HAPI container → *then* begin thesis fieldwork. Route through your organisation's data protection process, and record the dates. If OQ2 comes back positive, that is a disclosure obligation, not a research variable.

Once resolved, state plainly in Ch. 3 that the research uses synthetic and public data only, that the live instance was not used, and that pre-existing findings were remediated under organisational process before the research began.

### 🔴 R2 — Scope: the prompt specifies roughly three theses

Fourteen frameworks, twelve phases, 42 use cases, five layers, expert evaluation, performance testing, threat modelling, and a full manuscript. This is a doctoral programme's worth of work.

**Mitigation:** §14 cuts frameworks to four. §15 cuts use cases to four. §11 cuts phases to nine. §7 marks O7 as the designated casualty. Adopt these cuts explicitly in Ch. 1's scope section — a *stated, reasoned* boundary reads as rigour; an unstated one reads as an omission.

### 🟠 R3 — The "so what" risk

An examiner may say: *"You built an API gateway with an audit log. Gateways have existed for twenty years. What is new?"*

This is the question you must be able to answer in one sentence in the viva. Prepare it now:

> Conventional gateways authorise a *known client with fixed behaviour*. This layer authorises a *non-deterministic caller whose instructions can be rewritten by the very data it retrieves* — which is why the response gate, the structural data/instruction separation, and the semantically complete audit record are architecturally necessary rather than incremental.

If, after your literature review, you cannot defend that sentence, the contribution must be repositioned — most likely toward the empirical evaluation and the specification-limitation findings, which remain valuable regardless.

### 🟠 R4 — MCP is a moving target

The specification, particularly its authorisation model, has been revised since release and will change again during your candidature. A thesis built against a superseded revision reads as dated on submission.

**Mitigation:** pin and *date* the specification revision in Ch. 1 and Ch. 6. Frame contributions at the level of *architectural principles* (identity propagation, response minimisation, structural injection defence) which survive protocol churn, with the implementation as instantiation. Re-run the literature search in the final month and add a "developments during candidature" subsection in Ch. 8. Examiners respect this; they penalise silent staleness.

### 🟠 R5 — Prompt-injection evaluation is easy to do badly

If your defence is string-matching on retrieved text, a competent examiner will defeat it live in the viva. If your test scenarios were written by the same person who wrote the defence, the evaluation is circular.

**Mitigation:** architectural defence, not lexical (§13b). Write the attack scenarios *before* the defence and freeze them. Have someone else attempt to defeat v1 — ideally a security-literate colleague, documented as an independent adversarial review. Report residual risk honestly.

### 🟡 R6 — Three backends may be one too many

DHIS2 + FHIR + OCL triples the integration surface. OCL is public, read-only, low-sensitivity terminology data — governance-wise it is the least interesting of the three.

**Mitigation:** keep all three, but give OCL a deliberately minor role: it is the T0 tier and the injection *vector* in UC-C, not a governance subject in its own right. If time runs short, OCL is the connector to drop from evaluation while retaining it in the architecture. Say so in the scope section.

### 🟡 R7 — Evaluation may not survive the timeline

Building the layer will consume more time than planned, and evaluation is what gets compressed. A thesis with a fine architecture and a thin evaluation chapter is a pass; one with a modest architecture and a rigorous evaluation is a distinction.

**Mitigation:** write the adversarial test suite in Phase 5, *before* implementation. Run it continuously against v0 from day one. Then the evaluation chapter accumulates as you build rather than being written in the final fortnight.

### 🟡 R8 — Single-author, single-site, single-implementation

Threatens external validity; guarantees an examiner question.

**Mitigation:** claim *analytical* generalisation only (Yin's term — use it). Argue transferability structurally: the architecture depends on backends that expose per-user authorisation and audit, a property DHIS2, FHIR and most modern HIS share. Name the boundary condition explicitly: it degrades where the backend has no per-user authorisation model to preserve.

### 🟡 R9 — Terminology semantic scoring is lexical

Your README says so plainly; the tools are named `semantic_similarity` and `suggest_mapping`. If the thesis describes these as semantic AI services, an examiner who reads the code will catch the overclaim, and it will cost you credibility on everything else.

**Mitigation:** carry the README's honesty verbatim into the thesis. "Lexical retrieval heuristic producing candidates for human review" — and consider renaming the tools.

### 🟢 R10 — Contribution 3 is under-exploited

The re-runnable adversarial evaluation suite for MCP health integrations is likely your most reusable output, and the current framing buries it under the architecture.

**Mitigation:** promote it in Ch. 1 and Ch. 9. Release it openly. It is also the most publishable fragment if you want a paper out of this.

---

## What I need from you before Stage 2

I have made reasonable assumptions everywhere I could and flagged them. These are the items where a wrong assumption would waste real work. Ranked; the first three are blocking.

### Blocking

1. **Ethics status (R1).** Has OQ2 been answered — was real patient data ever written to `hapi.fhir.org`? Have the credentials been rotated? Has this been through your organisation's data protection process? I will not develop an evaluation design that touches the live instance until I know.
2. **University thesis regulations.** Word limit, chapter structure requirements, citation style (I assume APA 7 per your prompt), submission deadline, whether a research ethics application is required for expert interviews, and whether a prototype/artefact is formally examinable. Send the handbook if you have it — several of my recommendations (chapter count, scope cuts) are calibrated against guesses.
3. **Supervisor position.** Has a supervisor approved this direction? Specifically: are CISA and AAISM their requirement or your addition? I recommend dropping AAISM (§14) and that recommendation is easy to reverse but awkward to reverse late.

### High value

4. **Nepal legal instruments.** The Individual Privacy Act 2075 (2018) text and status; any health-sector data protection rules; any MoHP eHealth governance or HIS security guidance. You have access I do not. **[SOURCE VERIFICATION REQUIRED]** on everything I wrote in §14 about Nepali law.
5. **Test environment.** Can you stand up a local DHIS2 (Docker) and HAPI FHIR with synthetic data? Story US-072 in your own backlog calls for exactly this. The entire evaluation design depends on a disposable instance — this is the single highest-leverage engineering task after R1.
6. **PRAMS / SORS / WHO Risk Score algorithms** (your OQ1). If they exist, risk-based worklist prioritisation becomes available; if not, confirm so I can keep them firmly in future work.
7. **The Amakomaya OIDC implementation.** `mcp.amakomaya.com` already does phone + Keycloak → OAuth2/OIDC → JWKS signature/expiry/issuer verification. That is a **working identity component in your own ecosystem** and the obvious basis for architecture component ①. Can you share its source or a description? Reusing it turns "designed" into "implemented" for the hardest part of the architecture.
8. **Model and client specifics.** Which MCP client(s) and which model version will you evaluate against? Every agent-behaviour result must be conditioned on these.

### Useful

9. Architecture diagrams, prior coursework, or a research proposal already submitted.
10. Whether the `fhir-dhis2-plugin`, `dhis2-fhir-dhis2` and `ig-fhir-amakomaya` repositories are yours to cite and use — UC-27 (TEI↔Patient identity resolution) depends on the AMK Counselling ID NamingSystem.
11. Any existing literature collection, so Stage 3 extends rather than duplicates it.
12. Whether you intend to publish the artefact openly (affects the contribution statement and the licence — note `LICENSE` is currently an empty file while `pyproject.toml` declares MIT).

---

## Recommended next step

**Do not proceed to Stage 2 until item 1 is resolved.**

Once it is, Stage 2 produces the final research framework as a standalone document: title, problem statement, gap, questions, objectives, conceptual framework, methodology and contribution, at the level of detail a supervisor signs off and a proposal defence uses.

If R1 is already resolved, say so and I will begin Stage 2 immediately. If items 2 and 3 are outstanding but 1 is clear, I can still proceed — I will flag every assumption that the handbook would settle.

---

*Assumptions made in this document, all reversible: APA 7 citation style; ~35-week candidature; individual (not team) thesis; artefact is examinable; expert evaluation requires ethics approval; Nepal is the deployment jurisdiction; you have organisational authority over the Amakomaya systems described. Items marked* **[SOURCE VERIFICATION REQUIRED]**, **[REQUIRES YOUR DATA]** *and* **[REQUIRES UNIVERSITY APPROVAL]** *are unresolved and must not be carried into the manuscript unverified.*
