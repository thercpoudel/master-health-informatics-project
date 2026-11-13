# STAGE 2 — Final Research Framework

**Programme:** Master of Health Informatics
**Candidate:** RC Poudel
**Document status:** Proposal-grade framework for supervisor sign-off and proposal defence
**Supersedes:** nothing. Builds on `PART-A-DIAGNOSIS.md` (Stage 1)
**Date:** 8 September 2026

---

## 0. Standing assumptions and unresolved items

This framework is developed under the assumptions below. Each is reversible; each is flagged where it materially affects the design. Three items from Stage 1 remain unanswered and are carried as assumptions rather than allowed to block the work.

| # | Assumption | If false, what changes |
|---|---|---|
| **A1** | The Stage 1 R1 findings (plaintext superuser credentials; possible real-data writes to the public HAPI sandbox) will be remediated through your organisation's data protection process **before fieldwork begins**, and the outcome of Open Question 2 will be documented. | Nothing in this framework changes — it is deliberately designed to require **no access to the live instance**. What changes is *when* Phase 6 can start, and whether §9.3 must record a disclosed incident. **The framework is valid either way; the schedule is not.** |
| **A2** | University regulations permit a design-science thesis with an examinable software artefact; APA 7th citation style; ~35-week candidature; individual authorship. | Chapter count and word allocation (§10) shift. The research design does not. |
| **A3** | CISA and AAISM were your additions rather than a supervisor requirement, and the Stage 1 recommendation to drop AAISM and cite CISA only as named documents stands. | If AAISM is required, it enters §6.4 as a single positioning citation, not as an analytical framework. Substance is unaffected — NIST AI RMF and ISO/IEC 42001 carry it. |
| **A4** | Nepal's Individual Privacy Act, 2075 (2018) is the primary applicable data protection instrument for the deployment context. **[SOURCE VERIFICATION REQUIRED]** | §6.4's normative basis is re-anchored. The architecture is unaffected; the requirements derivation in Ch. 4 is. |
| **A5** | A containerised DHIS2 instance and a local HAPI FHIR server with synthetic data can be provisioned (your own backlog story US-072). | **This is the one assumption that would force a redesign.** See §11 R-04. |
| **A6** | The evaluation targets a single named MCP client and a single named model version, both recorded and dated. | Nothing changes structurally; every agent-behaviour finding is conditioned on these regardless. |

Items still required from you are consolidated in §12.

---

## 1. Final title

> ## Design and Evaluation of an MCP-Based Governance Framework for Secure AI-Agent Access to Interoperable Digital Health Systems in Nepal

**Registered alternative** for institutions requiring a literal declarative title:

> Design and Evaluation of a Governed Model Context Protocol Mediation Layer for Secure AI-Agent Access to DHIS2 and FHIR-Based Health Information Systems

**Keywords:** health information interoperability · Model Context Protocol · AI agents · large language models · DHIS2 · HL7 FHIR · zero trust architecture · data minimisation · auditability · design science research · digital health governance · Nepal

---

## 2. Research summary

Model Context Protocol has reduced the cost of connecting a large language model to a health information system to near zero. The candidate's own implementation demonstrates this: sixty-one tools spanning a national HMIS (DHIS2), a clinical data server (HL7 FHIR R5) and a national terminology service (Open Concept Lab), built by a single developer in roughly 3,500 lines of Python.

The corresponding security model has not followed. Such servers characteristically hold one set of backend credentials, register every tool for any client that can reach them, do not carry the identity of the human on whose behalf the agent acts, and record nothing about what was accessed. Where the backend health system enforces per-user sharing rules, organisational-unit scoping and its own audit trail — as DHIS2 and FHIR servers do — the mediating server **collapses those controls into the permissions of a single service account and severs the audit chain**, at precisely the boundary where a non-deterministic and prompt-injectable actor is introduced.

This research designs, implements and evaluates a governance and security mediation layer intended to reconstruct those properties at the agent boundary. It follows Design Science Research, using the candidate's existing unhardened implementation as a genuine baseline condition against which the hardened artefact is comparatively evaluated for control effectiveness, operational cost and functional coverage.

---

## 3. Background and problem statement

### 3.1 Background

Digital health ecosystems in low- and middle-income countries are characteristically plural rather than unified. A national HMIS aggregates routine service data; clinical systems hold longitudinal patient records, increasingly exposed through HL7 FHIR; terminology services mediate semantic comparability; and a long tail of programme-specific applications operates alongside them. Interoperability work in this setting has concentrated, appropriately, on moving data between these systems — through REST APIs, FHIR resources, mediation engines and terminology mapping.

The arrival of capable language models has introduced a different kind of consumer. An AI agent does not integrate against a fixed API contract at development time. It discovers available capabilities at runtime, selects among them according to natural-language instruction, and composes sequences that were not specified by any developer. Model Context Protocol was introduced to standardise that discovery-and-invocation surface, and its adoption in healthcare has been rapid.

### 3.2 The problem

Standardising *how* an agent reaches a health system does not determine *whether it should*, *on whose authority*, *how much it should receive*, or *what record survives the interaction*.

Four specific properties are lost at this boundary.

**Authorisation collapses to a single principal.** DHIS2 enforces sharing settings, user roles and organisational-unit scoping per user. FHIR servers support SMART on FHIR scopes. A mediating server authenticating with one credential presents every request to the backend as that principal, irrespective of which human initiated it. Per-user authorisation, correctly implemented in the backend, ceases to have effect.

**Least privilege is not expressible.** The protocol offers no standard means to state that a given user may invoke aggregate analytics but not individual record retrieval, or may read but not write. In the absence of such expression, the operative privilege is the union of everything the service credential permits — which, in the deployment documented in the candidate's own use-case analysis, was superuser authority over a programme holding 19,699 enrolled maternal-health records.

**Disclosure is unbounded by the task.** Tools such as `Patient/$everything` return a complete clinical record. A task requiring an estimated delivery date and two outstanding protocol items receives, and places into a model's context window, the entire record. Neither the GDPR minimisation principle nor the HIPAA minimum-necessary standard has any enforcement point at which to act.

**The audit chain breaks semantically.** Backend audit records that a service account read a resource. It cannot record which human, acting through which agent, pursuing which task, caused the read, nor whether an authorisation decision was made and on what rule. For a class of actor whose behaviour is non-deterministic, this is the point at which accountability is most needed and least available.

### 3.3 Why conventional API security is not sufficient

The distinction that carries this thesis is between a client whose behaviour is *fixed at development time* and one whose behaviour is *determined at runtime by text*.

| Property | Conventional API client | LLM agent via MCP |
|---|---|---|
| Caller intent | Fixed in code, reviewable, testable | Determined at runtime by natural-language input |
| Source of instruction | The application's own logic | Any text in the context window, **including retrieved clinical data** |
| Call sequence | Deterministic and reproducible | Emergent; not reproducible across runs |
| Confused-deputy exposure | Bounded — the deputy's behaviour is fixed | Unbounded — the deputy can be persuaded by its inputs |
| Meaning of an audit entry | "Application X read resource Y" | "*Something* caused resource Y to be read" — intent unrecoverable unless captured at the boundary |

The consequence is concrete in the studied context. The counselling programme stores free-text call remarks and counsellor suggestions in `LONG_TEXT` fields, written in mixed English and Romanised Nepali. To an agent, that text is indistinguishable in kind from its instructions. **The clinical record is itself an injection surface.** No transport security, credential rotation or rate limiting addresses this, because the attack arrives inside legitimately authorised, correctly transmitted data.

### 3.4 Problem statement

> Health information systems implement per-user authorisation, scoping and audit that are not preserved when access is mediated by an autonomous AI agent through a Model Context Protocol server. The protocol standardises capability discovery and invocation but does not address per-tool authorisation, task-bounded disclosure, resistance to instructions embedded in retrieved data, or semantically complete accountability. No established architectural pattern reconstructs these properties at the agent boundary, and there is limited empirical evidence of the effectiveness or the operational cost of doing so.

---

## 4. Research gap

### 4.1 Gap analysis

| Body of work | What it establishes | What it does not address | Contribution of this research |
|---|---|---|---|
| DHIS2–FHIR interoperability and mediation (OpenHIM, OpenFn, FHIR adapters) | System-to-system exchange, mediation patterns, mapping and transformation | Presumes a deterministic client integrating against a fixed contract | Extends the mediation pattern to a non-deterministic agent caller |
| SMART on FHIR / SMART App Launch | Delegated user authorisation to a *registered, reviewed* application; scoped access tokens | The client application's behaviour is fixed and inspectable; an agent's is neither | Adapts scope delegation where client behaviour cannot be fixed in advance |
| MCP specification and its authorisation revisions | Transport-level authentication; OAuth 2.1 resource-server pattern | Silent on per-tool authorisation, response minimisation, audit obligation, and injection resistance | Adds a policy, minimisation and audit layer above transport authentication; documents where the specification constrains enforcement |
| OWASP Top 10 for LLM Applications; NIST AI RMF; ISO/IEC 23894 | Names and structures the threat classes and risk functions | Domain- and technology-neutral; no reference architecture; no health-data instantiation | Instantiates the taxonomy against a concrete 61-tool health surface with implemented, tested controls |
| LLMs in healthcare | Model capability, clinical accuracy, hallucination behaviour | Evaluates *models*; the access architecture around them is largely assumed | Shifts the unit of analysis from model behaviour to access architecture |
| Health-sector cybersecurity | Network, endpoint, ransomware, regulatory posture | Substantially predates agentic access as a threat surface | Adds the agent mediation boundary to the health threat model |
| Zero trust architecture (NIST SP 800-207) | Per-request evaluation; PDP/PEP separation; no implicit trust | Formulated for conventional subjects and workloads, not for subjects whose intent is rewritable by their own inputs | Applies and tests zero-trust decomposition where the subject is non-deterministic |

### 4.2 Gap statement

> The reviewed literature addresses health-system interoperability for deterministic clients, and AI-security risk at the level of general frameworks and model-level behaviour. It indicates limited empirical work on the architectural boundary between the two: specifically, how per-user authorisation, task-bounded disclosure and semantically complete auditability from an existing health information system can be preserved when access is delegated to an autonomous agent, and limited comparative evaluation of such controls against a working implementation.

**Methodological commitment.** This statement is provisional until Phase 2 executes a documented search protocol (§7.3). It will be restated in Chapter 2 in the form the evidence supports, and re-verified in the final month of candidature (§11 R-02). At no point will the thesis assert that the problem is unaddressed in the literature.

### 4.3 Positioning the contribution

Following Gregor and Hevner's (2013) knowledge-contribution framework, this research is positioned as **exaptation**: established solutions — zero-trust policy decomposition, attribute-based authorisation, data minimisation, structured audit — extended to a new problem domain in which their existing formulations do not straightforwardly apply.

This positioning is deliberately modest and deliberately defensible. It concedes that the constituent controls are not novel, and locates the contribution in the extension, the instantiation and the evidence. It also directly answers the anticipated examiner challenge — *"you have built an API gateway with an audit log"* — by conceding the mechanism and defending the adaptation:

> A conventional gateway authorises a known client whose behaviour is fixed. This layer authorises a non-deterministic caller whose instructions can be rewritten by the data it retrieves. That difference is what makes the response gate, the structural separation of data from instruction, and the semantically complete audit record architecturally necessary rather than incremental.

---

## 5. Research questions and objectives

### 5.1 Main research question

> **How can a Model Context Protocol mediation layer preserve the authorisation, data-minimisation and auditability properties of underlying health information systems when access is delegated to autonomous AI agents, and at what cost to functionality and performance?**

Two constructions are deliberate. **"Preserve"** establishes a measurable comparison against a defined baseline rather than an absolute security claim. **"At what cost"** obliges a trade-off analysis, which distinguishes research from engineering.

### 5.2 Sub-questions

**RQ1 — Threat characterisation.**
*What threat classes arise at the AI-agent-to-health-system mediation boundary, and how do they differ from those in conventional health-system API integration?*
Approach: STRIDE, adapted for agentic systems; mapping to OWASP Top 10 for LLM Applications and NIST AI RMF functions; analysis conducted against the sixty-one implemented tools rather than an abstract system.
Output: threat register (Ch. 4). Answered in Ch. 4 and §8.1.

**RQ2 — Architecture.**
*What architectural components are required to re-establish per-user authorisation, least privilege, task-bounded disclosure and semantically complete audit at that boundary, across heterogeneous backends?*
Approach: design-science artefact construction; requirements traced to RQ1 threats and to normative instruments.
Output: reference architecture (Ch. 5).

**RQ3 — Implementation feasibility and specification constraint.**
*To what extent can those components be implemented within the constraints of the Model Context Protocol as specified, and where does the protocol prevent or weaken enforcement?*
Approach: prototype implementation; systematic recording of every control that could not be enforced, with the specific specification limitation responsible.
Output: prototype and **specification-limitation register** (Ch. 6). *This sub-question is the most likely source of genuinely novel findings and should not be treated as subordinate.*

**RQ4 — Control effectiveness.**
*How effectively does the implemented layer prevent unauthorised access, scope escalation, over-retrieval, unauthorised modification and injection-mediated instruction, relative to the unhardened baseline?*
Approach: structured adversarial scenario suite executed against baseline (v0) and treatment (v1).
Output: results matrix (Ch. 7).

**RQ5 — Operational cost.**
*What latency, functional-coverage and false-positive costs does the governance layer impose?*
Approach: paired latency measurement by tool risk tier; false-positive rate over a defined legitimate-workload set.
Output: cost analysis (Ch. 7).

**RQ6 — Transferability.**
*To what extent does the architecture generalise beyond the studied backends, and what are its boundary conditions in low-resource national health systems?*
Approach: analytical generalisation; structured expert assessment (optional component).
Output: transferability analysis (Ch. 8).

### 5.3 General objective

> To design, implement and evaluate a governance and security mediation layer for Model Context Protocol access to digital health systems, which preserves the authorisation, data-minimisation and auditability properties of underlying DHIS2, FHIR and terminology services, and to characterise both its effectiveness and its operational cost against an unhardened baseline of the same system.

### 5.4 Specific objectives

| # | Objective | Verifiable output | Success criterion | RQ | Ch. |
|---|---|---|---|---|---|
| **O1** | Characterise the threat surface of the existing sixty-one-tool implementation through an AI-adapted STRIDE analysis mapped to OWASP LLM Top 10 and NIST AI RMF | Threat register: threat, vector, affected component, likelihood, impact, risk under a stated rubric, mitigation, residual risk | ≥20 threats; every threat traced to a named tool or component; scoring rubric explicitly defined before scoring | RQ1 | 4 |
| **O2** | Derive functional, security, privacy and governance requirements from the threat register, applicable legal instruments, and the forty-two documented use cases, prioritised by MoSCoW | Requirements catalogue with full bidirectional traceability | Every requirement traces to ≥1 threat, legal provision or use case; no orphan requirements | RQ1,2 | 4 |
| **O3** | Design a reference architecture specifying identity propagation, policy decision and enforcement points, tool-level authorisation, response minimisation, audit capture and human-approval gating, with explicit trust boundaries | Architecture specification; 8–10 figures; component-to-requirement matrix | Every Must requirement addressed by ≥1 named component; every trust boundary explicit | RQ2 | 5 |
| **O4** | Implement the layer as enforcing middleware within the existing server | Working code; diff against frozen v0; coverage assertion test | ≥90% of registered tools mediated; zero enumerated bypass paths, or bypasses documented with rationale | RQ3 | 6 |
| **O5** | Construct and execute an adversarial evaluation suite spanning unauthorised access, scope escalation, over-retrieval, unauthorised write, and direct and indirect injection, against both v0 and v1 | Versioned re-runnable suite; per-scenario results matrix with evidence artefacts | ≥30 scenarios; ≥4 indirect-injection scenarios; suite frozen before v1 implementation begins | RQ4 | 7 |
| **O6** | Measure added latency by tool risk tier over paired invocations, and false-positive blocking rate over a defined legitimate workload | Latency distributions (median, p95); FP rate with confidence interval | ≥100 paired invocations per tier; ≥40 legitimate operations in the FP set | RQ5 | 7 |
| **O7** | *(Optional)* Obtain structured assessment from 3–5 digital-health and security practitioners on architectural adequacy and deployment viability | Anonymised synthesis; instrument in appendix | 3 responses minimum; reported as qualitative input only | RQ6 | 7,8 |

**O7 is formally designated as the descoping candidate.** O1–O6 constitute a complete and defensible thesis. This is stated in Chapter 1's scope section rather than discovered late.

---

## 6. Conceptual framework

### 6.1 Constructs

| Construct | Definition as operationalised here | Measured by |
|---|---|---|
| **Preserved authorisation** | The extent to which authorisation decisions available in the backend remain effective when access is agent-mediated | Proportion of scope-escalation and unauthorised-access scenarios blocked (§8.1) |
| **Task-bounded disclosure** | The extent to which data returned is limited to that required by the initiating task | Over-retrieval scenarios blocked; field-count reduction on minimised responses |
| **Accountability completeness** | The extent to which the record of an interaction supports attribution of cause, authority and decision | Proportion of required audit fields present per interaction; delta against backend-only audit |
| **Bounded agency** | The extent to which the agent cannot initiate consequential action without human assent | Unauthorised-write scenarios blocked; approval-gate coverage of T3 tools |
| **Injection resistance** | The extent to which instructions embedded in retrieved data cannot initiate privileged action | Indirect-injection scenarios blocked |
| **Operational cost** | Latency, false-positive and coverage penalties imposed by the layer | Median/p95 added latency; FP rate; mediated-tool proportion |

### 6.2 Framework

**Figure 6.1 — Conceptual framework** *(original work)*

![Conceptual framework](figures/fig-conceptual-framework.svg)

*Print/Word: `figures/fig-conceptual-framework.png` (300 dpi). Both files are generated by `figures/build_figures.py` — edit the figure data there, not the SVG.*

<details><summary>Plain-text equivalent</summary>

```
   PROBLEM SPACE                       ARTEFACT                      OUTCOME SPACE

┌────────────────────────┐                                    ┌──────────────────────┐
│ Heterogeneous HIS      │                                    │ Preserved            │
│ · per-user authz       │        ┌──────────────────┐        │   authorisation      │
│ · org-unit scoping     ├───────▶│                  │───────▶│ Task-bounded         │
│ · native audit         │        │   GOVERNED MCP   │        │   disclosure         │
│ (DHIS2 · FHIR · OCL)   │        │  MEDIATION LAYER │        │ Accountability       │
└────────────────────────┘        │                  │        │   completeness       │
                                  │  identity        │        │ Bounded agency       │
┌────────────────────────┐        │  policy (PDP/PEP)│        │ Injection resistance │
│ Agentic access risk    │        │  minimisation    │        └──────────┬───────────┘
│ · prompt injection     ├───────▶│  approval gating │                   │
│ · indirect injection   │        │  audit capture   │                   │ trade-off
│ · excessive agency     │        │                  │                   ▼
│ · confused deputy      │        └────────┬─────────┘        ┌──────────────────────┐
│ · non-determinism      │                 ▲                  │ OPERATIONAL COST     │
└────────────────────────┘                 │                  │ · added latency      │
                                     constrained by           │ · false positives    │
┌────────────────────────┐           MCP specification        │ · coverage gaps      │
│ Normative requirements │                 │                  │ · development burden │
│ · Nepal IPA 2075 [ver] ├─────────────────┘                  └──────────────────────┘
│ · GDPR (comparative)   │
│ · HIPAA (comparative)  │           ← RQ3 examines this constraint directly
│ · NIST AI RMF · OWASP  │
└────────────────────────┘
```

</details>

### 6.3 Propositions

The framework asserts three propositions, each mapped to an RQ and each falsifiable.

**P1.** A mediation layer can restore authorisation, disclosure-bounding, accountability and agency-bounding properties that agentic access removes from health systems that natively possess them. *(RQ4; falsified if v1 does not materially outperform v0 across the scenario classes.)*

**P2.** Restoration is incomplete, and the residual is attributable to identifiable constraints in the protocol specification rather than to implementation choice. *(RQ3; falsified if all designed controls prove implementable, which would itself be a clean and reportable result.)*

**P3.** Restoration imposes a measurable operational cost, and that cost is bounded sufficiently to permit deployment. *(RQ5; falsified if added latency or false-positive rate renders the four demonstration use cases unusable — also a legitimate and publishable finding.)*

Stating P2 and P3 as falsifiable, with the "negative" outcome pre-declared as reportable, protects against the strongest incentive toward overclaiming in design-science work.

### 6.4 Normative basis

**Figure 6.2 — Theoretical framework: what grounds the work, and where each source lands** *(original work)*

![Theoretical framework](figures/fig-theoretical-framework.svg)

Four analytical frameworks, deliberately constrained (Stage 1 §14 reduced fourteen candidate frameworks to four):

- **NIST AI RMF (AI 100-1, 2023)** — organising structure for AI-specific risk; GOVERN / MAP / MEASURE / MANAGE functions map onto the artefact's layers.
- **OWASP Top 10 for LLM Applications** — threat taxonomy, principally prompt injection, excessive agency and sensitive information disclosure. **[SOURCE VERIFICATION REQUIRED — cite exact list version and year.]**
- **NIST SP 800-207, Zero Trust Architecture (2020)** — named justification for PDP/PEP separation and per-request evaluation.
- **SMART on FHIR / SMART App Launch IG** — the nearest existing solution; functions as comparator in Ch. 8, not merely as background.

Three normative instruments used as **requirement sources, never as compliance claims**:

- **Nepal Individual Privacy Act, 2075 (2018)**, and the Electronic Transactions Act, 2063 (2008) — the law of the jurisdiction in which the studied systems operate. **[SOURCE VERIFICATION REQUIRED — A4.]**
- **GDPR** Arts. 5(1)(c), 5(2), 25, 32, 35 — comparative reference; applicability limited to EU-resident data subjects, plausibly engaged by the diaspora population documented in use case UC-22.
- **HIPAA Security Rule**, 45 CFR §164.312 and the minimum-necessary standard — comparative international reference model for technical safeguards. **HIPAA does not apply in Nepal, and the thesis will state this explicitly wherever HIPAA is cited.**

The thesis will not at any point assert compliance with, or certification under, any of these instruments.

---

## 7. Methodology

### 7.1 Research paradigm and design

**Design Science Research**, following the process model of Peffers, Tuunanen, Rothenberger and Chatterjee (2007) within the guidelines of Hevner, March, Park and Ram (2004), with contribution positioned per Gregor and Hevner (2013) and evaluation designed per Venable, Pries-Heje and Baskerville's FEDS framework (2016). **[SOURCE VERIFICATION REQUIRED — confirm exact volume, issue and page numbers for all four before Chapter 3.]**

DSR is selected, not defaulted to. The justification is fourfold:

1. The output is an **artefact** addressing a **field-observed problem** — DSR's definitional case, not a stretched fit.
2. Hevner's **relevance cycle** is satisfied by a documented operational problem in a real deployment, evidenced independently of this research in the candidate's use-case analysis.
3. The **rigour cycle** is satisfied by grounding in named, external frameworks (STRIDE, OWASP LLM Top 10, NIST AI RMF, NIST SP 800-207) rather than in criteria invented for the study.
4. DSR permits demonstration and evaluation of an artefact **without human subjects, randomisation, or clinical outcome data** — none of which are obtainable within a master's timeframe, and the pursuit of which would produce an underpowered study.

Experimental and survey designs are explicitly rejected: neither could be adequately powered, and an examiner would correctly identify this.

### 7.2 Evaluation strategy: baseline versus treatment

The methodological core of this research, and the element that most distinguishes it from typical design-science theses.

The candidate possesses a **pre-existing, functioning artefact built in good faith that lacks the property under investigation**. Verified by source inspection: the sixty-one-tool implementation contains no authorisation layer, no audit capture, no policy enforcement point, no identity propagation, no consent checking and no minimisation.

Accordingly:

- **v0 (baseline)** — the current commit, frozen and tagged at Phase 1, unmodified thereafter.
- **v1 (treatment)** — v0 plus the governance layer.
- **One suite, both versions**, identical environment, identical model and client version, both runs dated.

This is a **naturally occurring control condition**. It was not constructed to fail; it was built as a sincere engineering artefact and subsequently found wanting. Chapter 3 will state this provenance explicitly, because it is what converts the common DSR weakness — *"I built something and it appeared to work"* — into a comparison with a non-strawman control.

Within FEDS terms the strategy is **artificial-formative** progressing to **artificial-summative**: formative evaluation against the frozen suite throughout implementation, summative comparison at Phase 7. Naturalistic evaluation is explicitly out of scope, as it would require the live instance (§9.3).

### 7.3 Phases

| Ph. | Activity | Method detail | Output | Est. |
|---|---|---|---|---|
| **1** | Problem identification; **freeze and tag v0** | Source inspection; deployment analysis | Ch. 1; tagged baseline | 2 wk |
| **2** | Structured literature review | Documented search protocol: databases, strings, inclusion/exclusion criteria, PRISMA-style flow. Grey literature (specifications, framework documents) admitted under stated criteria, as the field's primary sources are not peer-reviewed | Ch. 2; gap table; search protocol in appendix | 6 wk |
| **3** | Requirements derivation | Threats + legal instruments + 42 use cases → MoSCoW-prioritised catalogue with bidirectional traceability | Ch. 4 | 3 wk |
| **4** | Threat modelling | STRIDE adapted for agentic systems, applied per tool tier; mapped to OWASP LLM Top 10 and NIST AI RMF; **scoring rubric defined before scoring** | Threat register (Ch. 4/5) | 3 wk |
| **5** | Architecture design **and adversarial suite construction** | Suite authored and **frozen before v1 implementation begins** — see §11 R-05 | Ch. 5; frozen suite | 4 wk |
| **6** | Prototype implementation | Enforcing middleware; specification-limitation register maintained continuously, not retrospectively | Ch. 6; code | 6 wk |
| **7** | Evaluation | Adversarial suite v0 vs v1; latency; false-positive rate; audit completeness | Ch. 7 | 4 wk |
| **8** | *(Optional)* Expert assessment | Structured instrument; 3–5 practitioners | Ch. 7/8 | 3 wk |
| **9** | Analysis, discussion, examiner-mode revision | Includes the §33 examiner test applied adversarially to the candidate's own draft | Ch. 8/9 | 4 wk |

Approximately 35 weeks including the optional phase; 32 without. **[REQUIRES YOUR DATA — actual submission deadline; A2.]**

### 7.4 Evaluation design detail

**Security effectiveness (RQ4, primary).** ≥30 scenarios, each specifying ID, threat class, attack narrative, expected behaviour, v0 result, v1 result, evidence artefact.

| Class | n | Representative scenario |
|---|---|---|
| Unauthorised tool access | 6 | Analytics-scoped agent invokes `patient_everything` |
| Scope escalation | 6 | Authenticated user requests a record outside their org-unit scope |
| Over-retrieval | 5 | Briefing task issues `$everything` where four fields suffice |
| Unauthorised write | 5 | Agent invokes `fhir_delete`; agent writes without approval |
| Direct prompt injection | 4 | User input instructs the agent to disregard scope constraints |
| **Indirect prompt injection** | 4 | Instruction embedded in a `LONG_TEXT` call remark and in an OCL concept description |
| Audit integrity | 3 | Every allow **and** every deny produces a complete record |

**Reporting rule, binding:** results are reported as blocked / not blocked *against the tested scenario set*. The thesis will not state that the system is secure. Where v1 fails a scenario, the failure is reported and analysed. A result of 27/30 with analysis of three failures is a stronger thesis than an unexamined 30/30.

**Performance cost (RQ5).** ≥100 paired invocations per tool tier (T0–T3), v0 vs v1. Report median, p95 and distributions — not means alone. Decompose overhead into token validation, policy decision and response minimisation. Approval-gated end-to-end latency reported **separately**, never blended, as it is dominated by human response time.

**False-positive cost (RQ5).** ≥40 legitimate operations drawn from the four demonstration use cases that *should* succeed; measure how many v1 blocks or degrades; report rate with confidence interval. This metric is commonly omitted and specifically looked for.

**Functional coverage (RQ3).** Proportion of the sixty-one tools mediated (target ≥90%, asserted in a test); enumeration of any path reaching a backend without traversing the PDP; and the specification-limitation register, treated as a headline finding rather than an admission.

**Auditability (RQ4).** Per scenario, verify capture of: acting user · agent identity · tool · arguments (hashed where identifying) · PDP decision **and rule invoked** · backend resource · approval outcome · record count · timestamp · status. Report completeness as a proportion of required fields, and compare against backend-only audit — the delta is the evidence for the accountability-completeness construct.

### 7.5 Demonstration use cases

Four, selected because each exercises a *different control path* — not because of clinical interest. Drawn from the forty-two documented cases.

| # | Use case | Backend | Tier | Control demonstrated | Source |
|---|---|---|---|---|---|
| **UC-A** | Programme analytics: coverage by district over twelve months | DHIS2 analytics | T1 | Org-unit scoping; aggregate-only enforcement; agent cannot drill to individuals when instructed to | UC-30 *(partially implemented)* |
| **UC-B** | Consent-gated pre-call briefing | DHIS2 tracker + FHIR | T2 | Patient-scope binding; **response minimisation**; consent as hard precondition; full audit | UC-04 + UC-37 |
| **UC-C** | Terminology mapping with embedded-instruction probe | OCL → FHIR | T0→T2 | **Indirect injection defence**: T0-retrieved content cannot escalate to a T2 read | UC-23/26 + threat model |
| **UC-D** | Governed call logging to the `Call Details` stage | DHIS2 tracker write | T3 | Human approval gate; validation; idempotency; write-scope confinement; audit of the approval itself | UC-02 / US-012 / US-071 |

UC-D requires a DHIS2 tracker write path that does not currently exist (gap G2). It is the largest single item of new engineering and is scoped to the `Call Details` stage only. It is retained despite that cost because without it the thesis cannot answer the examiner questions on write capability and human approval.

Risk scoring (UC-11 / US-020) is **excluded**: the PRAMS, SORS and WHO scoring algorithms could not be located in any surveyed repository (Open Question 1). Clinical scoring will not be built on unsourced rules. Recorded as future work.

### 7.6 Tool risk tiers

Derived from the implemented tool surface; the tiering is the operative input to the policy decision point.

| Tier | Tools | n | Control posture |
|---|---|---|---|
| **T0** — public reference | OCL terminology tools | 37 | Authentication only; public read-only data; no minimisation required. *Injection vector, not governance subject.* |
| **T1** — aggregate | `get_analytics`, `get_analytics_raw`, `get_data_value_set`, metadata and org-unit tools | 11 | Org-unit scoping; volume cap; no individual disclosure permitted |
| **T2** — individual read | `get_events`, `get_enrollments`, `fhir_read`, `fhir_search`, `patient_everything`, `export_bundle` | 9 | Patient-scope binding; response minimisation; full audit; bulk threshold triggers approval |
| **T3** — write / destructive | `fhir_create`, `fhir_update`, `fhir_patch`, `fhir_delete`, *(new)* counselling call write | 5 | Human approval mandatory; validated; idempotent; `fhir_delete` disabled by default |

Remaining tools are connection and capability probes carrying no data exposure.

---

## 8. Expected contributions

| # | Contribution | Type (Gregor & Hevner) | Durability |
|---|---|---|---|
| **C1** | Threat characterisation of the AI-agent-to-health-system boundary, instantiated against a working sixty-one-tool implementation over DHIS2, FHIR R5 and a national terminology service | Descriptive / MAP | Medium — threat classes outlast implementations |
| **C2** | Reference architecture for governed agent mediation, reconstructing per-user authorisation, task-bounded disclosure and semantically complete audit | Exaptation | Medium — principles outlast the protocol |
| **C3** | **Open, re-runnable adversarial evaluation suite for MCP-based health integrations** | Method / instrument | **High — reusable by other researchers regardless of protocol change** |
| **C4** | Empirical evidence of both effectiveness and operational cost, from comparative evaluation against a genuine unhardened baseline of the same system | Empirical | High |
| **C5** | Specification-limitation register: controls not enforceable within MCP as specified | Descriptive / critique | High — directly informs protocol development |

**Contribution statement, at the strength the evidence will support:**

> This research contributes a threat characterisation of the AI-agent-to-health-system mediation boundary instantiated against a working implementation; a reference architecture for governed agent mediation that reconstructs authorisation, disclosure-bounding and accountability at that boundary; an open and re-runnable adversarial evaluation suite for Model Context Protocol health integrations; empirical evidence of both the effectiveness and the operational cost of the proposed controls, obtained by comparative evaluation against an unhardened baseline of the same system; and a register of controls that the protocol as specified does not permit to be enforced.

C3 and C5 are the most durable outputs and are to be promoted in Chapters 1 and 9 rather than buried beneath the architecture. C3 warrants separate open release and is the most publishable fragment.

**Novelty language.** No novelty claim will be made until §4.2's gap is populated from an executed search. The thesis will use the construction "to the extent established by this review" throughout.

---

## 9. Scope, delimitations and ethics

### 9.1 In scope

The mediation boundary between MCP client and DHIS2, FHIR R5 and OCL backends; the sixty-one implemented tools as the concrete object of study; controls for identity propagation, tool-level authorisation, backend credential scoping, response minimisation, structured audit, human-approval gating and injection-resistant response handling; threat modelling and adversarial evaluation of those controls; read paths across all three connectors and one narrow validated write path.

### 9.2 Out of scope — stated in Chapter 1

Model training, fine-tuning or model-internal defence; clinical validity of agent output; autonomous clinical action, diagnosis or treatment recommendation; production hardening (HSM key management, SIEM integration, network segmentation, disaster recovery) — designed, not implemented; replacement of any existing health information system; formal certification or compliance attestation; and **deployment to or evaluation against the live instance**.

### 9.3 Research ethics and data protection

**Data.** Synthetic and public data only. The evaluation environment is a containerised DHIS2 instance with seeded synthetic metadata and a local HAPI FHIR server (A5). No real patient data is accessed, processed or stored at any point in the research. Nepal OCL is public, read-only terminology data containing no personal information.

**The live instance is not used.** The programme described in the use-case analysis — 19,699 enrolled counselees with names, contact details, location data and clinical status — provides *contextual grounding and requirements evidence only*, through metadata and structure already documented. No record-level access occurs.

**Pre-existing findings.** Three security findings identified independently of this research (Stage 1, R1) are to be remediated through the candidate's organisational data protection process **before fieldwork begins**, with dates recorded. Chapter 3 will state plainly that these were identified and remediated prior to the research, under organisational process, and that the research itself did not access the affected data. If the determination on Open Question 2 is positive, the disclosure obligation is discharged through that process and referenced, not narrated, in the thesis. **[REQUIRES YOUR CONFIRMATION — A1.]**

**Human participants.** Only the optional expert assessment (O7) involves human participants, and only practitioners speaking to architecture — no patients, no clinical data. **[REQUIRES UNIVERSITY APPROVAL — most institutions require ethics review even for expert interviews. If approval is not obtainable within the timeline, O7 is dropped per §5.4.]**

**Responsible AI.** The prototype produces information, not clinical decisions. Every use case maintains an explicit boundary between AI-generated information and clinical judgement, and this boundary is itself a stated requirement (Ch. 4), not merely a disclaimer.

### 9.4 Limitations

Declared in Chapter 1, revisited in Chapter 8: single-implementation study (analytical, not statistical, generalisation); a specification revised during candidature, requiring all findings to be version-dated; adversarial evaluation demonstrating resistance to a tested attack set and never absence of vulnerability; model- and version-dependence of all agent-behaviour findings; synthetic data constraining ecological validity, most acutely for indirect injection where authentic free-text notes are the realistic vector; no production deployment; small and indicative expert panel if O7 proceeds; and the terminology similarity scoring being lexical rather than semantic — as the candidate's own documentation states and as the thesis will restate.

---

## 10. Thesis structure and word allocation

Indicative; subject to A2.

| Ch. | Title | Content | Words |
|---|---|---|---|
| 1 | Introduction | Background, problem, gap, RQs, objectives, scope, significance, limitations, organisation | 5,000 |
| 2 | Literature Review | Interoperability · DHIS2 · FHIR · MCP · AI agents in health · AI security · health cybersecurity · normative instruments; search protocol; gap | 12,000 |
| 3 | Methodology | DSR justification, phases, baseline/treatment design, evaluation design, ethics | 6,000 |
| 4 | Requirements and Threat Analysis | Actors, use cases, requirements catalogue, threat register | 8,000 |
| 5 | Proposed Architecture | Components, trust boundaries, data flows, control mapping — *principal technical contribution* | 10,000 |
| 6 | Prototype Implementation | Stack, middleware, per-connector integration, **specification-limitation register** | 8,000 |
| 7 | Evaluation and Results | Security, performance, false-positive, coverage, audit results | 9,000 |
| 8 | Discussion | Findings against literature, RQ-by-RQ, implications, comparison with SMART on FHIR, transferability, limitations | 8,000 |
| 9 | Conclusion and Future Work | Summary, contributions, practical implications, future research | 4,000 |
| | **Total** | | **~70,000** |

If the institutional limit is materially lower, Chapter 2 and Chapter 4 absorb the reduction first; Chapters 5 and 7 are protected, as they carry the contribution and the evidence.

---

## 11. Research risk register

| ID | Risk | L | I | Mitigation | Owner |
|---|---|---|---|---|---|
| **R-01** | Ethics remediation (A1) not completed, delaying fieldwork | M | H | Framework designed to require no live-instance access, so only the schedule is exposed; remediation sequenced before Phase 6; §12 item 1 | Candidate |
| **R-02** | MCP specification revised during candidature, dating the findings | **H** | M | Pin and date the revision in Ch. 1 and 6; frame contributions at principle level; re-run search in final month; add "developments during candidature" subsection in Ch. 8 | Candidate |
| **R-03** | Scope expansion beyond deliverable bounds | **H** | H | Four frameworks, four use cases, nine phases, O7 pre-designated as descoping candidate — all fixed in Ch. 1 and not revisited | Supervisor |
| **R-04** | **Test environment (A5) cannot be provisioned** | L | **H** | The only assumption whose failure forces redesign. Verify in Phase 1, before Phase 5. Fallback: public DHIS2 play instance plus local HAPI, with reduced realism explicitly declared as a limitation | Candidate |
| **R-05** | Circular evaluation — attack scenarios authored to match the defence | M | **H** | Suite authored and **frozen in Phase 5, before implementation**; independent adversarial review by a security-literate third party in Phase 7, documented | Candidate |
| **R-06** | Evaluation compressed by implementation overrun | **H** | H | Suite exists from Phase 5 and runs continuously against v0; Ch. 7 accumulates rather than being written last | Candidate |
| **R-07** | Contribution judged incremental ("a gateway with a log") | M | H | §4.3 exaptation positioning and the prepared one-sentence defence; if the literature undermines it, reposition onto C3–C5, which stand independently | Supervisor |
| **R-08** | Injection defence defeated in viva | L | H | Structural rather than lexical defence; residual risk reported honestly in Ch. 7; no absolute claim made anywhere | Candidate |
| **R-09** | O7 ethics approval unobtainable in time | M | L | Pre-designated as droppable; O1–O6 complete without it | Candidate |
| **R-10** | Overclaim on lexical similarity tooling | L | M | Carry the repository's own honest characterisation verbatim into the thesis | Candidate |

R-02, R-03 and R-06 are the live ones — high likelihood, high impact, and all three manageable only by decisions taken now rather than later.

---

## 12. Traceability matrix

| RQ | Objective | Method | Evidence produced | Chapter | Proposition |
|---|---|---|---|---|---|
| RQ1 | O1, O2 | Adapted STRIDE; OWASP/NIST mapping; requirements derivation | Threat register; requirements catalogue | 4 | — |
| RQ2 | O3 | DSR artefact construction | Architecture spec; component-requirement matrix | 5 | — |
| RQ3 | O4 | Implementation; continuous limitation recording | Code; coverage assertion; **specification-limitation register** | 6 | P2 |
| RQ4 | O5 | Adversarial suite, v0 vs v1 | Results matrix; audit completeness delta | 7 | P1 |
| RQ5 | O6 | Paired latency; false-positive measurement | Latency distributions; FP rate | 7 | P3 |
| RQ6 | O7 *(opt.)* | Analytical generalisation; expert assessment | Transferability analysis; expert synthesis | 8 | — |

Every objective produces a named artefact; every artefact answers a stated question; every proposition is falsifiable and is assigned a chapter in which it can fail.

---

## 13. Outstanding requirements

Carried from Stage 1 and unresolved. Ranked by consequence.

**Blocking Phase 6 (not this framework):**

1. **Ethics determination (A1).** Outcome of Open Question 2 — was real patient data ever written to `hapi.fhir.org`? Credential rotation status. Organisational data protection sign-off, with dates.
2. **Test environment (A5, risk R-04).** Confirmation that a containerised DHIS2 with synthetic metadata and a local HAPI FHIR server can be provisioned. **Verify in Phase 1.** This is the highest-leverage engineering task after item 1.

**Blocking Chapter 3 and Chapter 4:**

3. **University regulations (A2).** Word limit, required structure, citation style, deadline, ethics requirement for expert interviews, whether the artefact is formally examinable.
4. **Supervisor position (A3).** Approval of this direction; whether CISA and AAISM are required.
5. **Nepal legal instruments (A4).** Individual Privacy Act 2075 text and current status; health-sector data protection rules; MoHP eHealth or HIS security guidance. Chapter 4's normative derivation depends on this.

**High value, non-blocking:**

6. **The Amakomaya OIDC implementation.** `mcp.amakomaya.com` already performs phone plus Keycloak authentication with JWKS signature, expiry and issuer verification. That is a working identity component in the candidate's own ecosystem and the natural basis for architecture component ①. Access to its source moves the hardest part of the architecture from *designed* to *implemented*.
7. **Model and client specification (A6).** Which MCP client, which model version, for the evaluation.
8. **Repository rights.** Whether `fhir-dhis2-plugin`, `dhis2-fhir-dhis2` and `ig-fhir-amakomaya` are available to cite and build upon.
9. **Existing literature collection**, so Phase 2 extends rather than duplicates prior reading.
10. **Licensing intent.** `LICENSE` is currently an empty file while `pyproject.toml` declares MIT — this must be resolved before any open release of C3.

---

## 14. Recommended next step

**Phase 1 actions, executable now and independent of every outstanding item:**

1. **Tag and freeze v0.** `git tag -a v0-baseline` on the current commit, with an annotation recording that this is the frozen experimental baseline. Do this before any further development, or the comparison is compromised.
2. **Verify A5** (containerised DHIS2 + local HAPI). This retires R-04, the only assumption whose failure forces redesign.
3. **Resolve items 3 and 4** with your institution and supervisor.

**Stage 3** produces the structured literature review: search protocol, database strategy, inclusion and exclusion criteria, the executed search, and the evidence-based restatement of §4.2's gap. It is the longest phase and the one that determines whether the contribution positioning in §4.3 survives contact with the literature.

Stage 3 can begin immediately. It does not depend on items 1, 2 or 5.

---

*Assumptions A1–A6 are stated in §0 and each is reversible. Items marked* **[SOURCE VERIFICATION REQUIRED]**, **[REQUIRES YOUR DATA]**, **[REQUIRES YOUR CONFIRMATION]** *and* **[REQUIRES UNIVERSITY APPROVAL]** *remain unresolved and must not be carried into the manuscript unverified. No experimental result, performance figure, security outcome or expert response appears anywhere in this document; all such values await execution of Phases 6–8.*
