

# Design and Evaluation of an MCP-Based Governance Framework for Secure AI-Agent Access to Interoperable Digital Health Systems in Nepal {-}

&nbsp;

**Master Thesis — Final Report (Master Working Document)**

Submitted in partial fulfillment of the requirements for the degree of

**Master of Health Informatics** *[TO BE VERIFIED — confirm full degree title]*

&nbsp;

| | |
|---|---|
| **Candidate** | RC Poudel |
| **Supervisor** | [TO BE COMPLETED] |
| **Institution** | [TO BE COMPLETED] |
| **Department** | [TO BE COMPLETED] |
| **Credit weighting** | 12 credits *[TO BE VERIFIED — credit system and nominal study hours]* |
| **Document version** | Master working draft v1.0 |
| **Date of this version** | September 21, 2026 |
| **Target presentation** | End of November 2026 |
| **Submission date** | [TO BE COMPLETED] |

&nbsp;

> **STATUS OF THIS DOCUMENT.** This is a living master report, not a submittable thesis. It consolidates the work completed to date and is updated as the project progresses. Chapters 1 through 6 describe work that exists and can be verified against the repository. Chapter 7 contains no results, because none have yet been produced. Sections that depend on outstanding work are marked, not filled. No result, citation, participant, date, approval, or system capability has been invented anywhere in this document.



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```



# Thesis Progress Summary {-}

*This section is updated whenever the report is revised. It is the first thing a supervisor should read.*

| Item | Status |
|---|---|
| **Date of this version** | September 21, 2026 |
| **Overall status** | Research design complete; software baseline complete and verified; governance layer not yet implemented; no evaluation results exist |
| **Target presentation** | End of November 2026 (approximately 10 weeks from this version) |
| **Next milestone** | M1 — freeze and tag the baseline artifact; provision the test environment; submit the ethics application (Week 1, September 21–27, 2026) |

## Completed work {-}

- **Software baseline (v0).** A Model Context Protocol server exposing three independent connectors — DHIS2 (13 tools), HL7 FHIR R5 (11 tools) and Nepal's Open Concept Lab terminology service (37 tools) — totaling 61 registered tools, 5 resources and 7 prompts across 4,023 lines of Python. All 69 tests pass; linting is clean. Verified at commit `fd58001`. See Chapter 6 and Appendix H.
- **Baseline verification.** The absence of every governance control specified by this research has been verified by source inspection, with the commands and their outputs recorded so that a reader can repeat the verification (Appendix H).
- **Research design.** Problem statement, research questions, objectives, methodology, requirements, threat analysis and the proposed architecture are drafted at substantive length (Chapters 1, 3, 4, 5).
- **Evaluation design.** Instruments, procedures, counts and reporting rules are specified in advance of execution (Chapter 7 and the evaluation and test plan).
- **Expert assessment instrument.** Drafted and ready for ethics submission (Appendix A).
- **Planning documents.** Scope and feasibility analysis, ten-week work plan, evaluation and test plan, implementation progress tracker, supervisor review questionnaire, presentation outline and final-week schedule.

## Work in progress {-}

- None. The next phase of work begins in Week 1 of the schedule.

## Remaining work {-}

| # | Item | Chapter | Scheduled |
|---|---|---|---|
| 1 | Freeze and tag the baseline; provision the test environment | 6 | Week 1 |
| 2 | Execute the structured literature search | 2 | Weeks 2–6 |
| 3 | Complete the threat register (12 of at least 20 threats drafted) and the requirements catalog | 4 | Week 2 |
| 4 | Author and freeze the adversarial suite and legitimate-workload set | 7 | Week 3 |
| 5 | Implement the governance layer (0 of 8 components built) | 6 | Weeks 4–6 |
| 6 | Execute the evaluation against both versions | 7 | Weeks 7–8 |
| 7 | Write the results, discussion and conclusion against actual data | 7, 8, 9 | Week 9 |
| 8 | Assemble, submit and present | — | Week 10 |

## Pending evidence {-}

All experimental results; the literature search output; the specification-limitation register; audit record samples; expert assessment responses; the independent adversarial review. None of these exists at the date of this version, and no placeholder in this report has been filled with an estimate.

## Pending supervisor feedback {-}

Twenty-three decisions and institutional parameters are outstanding, consolidated in the supervisor review questionnaire. The items that block work are: the credit weighting in study hours, the submission deadline, the presentation date, the ethics route and its turnaround, and confirmation of the proposal's status.



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```



# Document Structure and Provenance {-}

## Relationship to the required thesis structure {-}

This report retains the nine-chapter structure in which the thesis was drafted. That structure already covers the required content, and renumbering it would break several hundred internal cross-references and introduce errors that add no academic value. The mapping below shows where each required element is located.

| Required structure | Location in this report |
|---|---|
| Chapter 1 — Introduction | Chapter 1 |
| Chapter 2 — Literature Review | Chapter 2 |
| Chapter 3 — Research Methodology | Chapter 3 |
| Chapter 4 — System Analysis and Design | Chapter 4 (analysis, requirements, threat model) and Chapter 5 (architecture and design) |
| Chapter 5 — Implementation | Chapter 6 |
| Chapter 6 — Testing and Evaluation | Chapter 7, sections 7.1 through 7.7 (design, instruments and procedures) |
| Chapter 7 — Results | Chapter 7, results tables (currently empty; see the chapter status note) |
| Chapter 8 — Discussion | Chapter 8 |
| Chapter 9 — Conclusion and Recommendations | Chapter 9 |

## Provenance of this document {-}

Chapters 1 through 9, the references and the appendix definitions are taken from the thesis working documents in the project repository. Spelling has been normalized to US English for this consolidated report; the wording is otherwise unchanged. The front matter, progress summary and this section are new to this document.

## Conventions used {-}

| Marker | Meaning |
|---|---|
| **[TO BE COMPLETED]** | Awaiting a decision, an institutional fact, or a piece of writing |
| **[TO BE VERIFIED]** | Asserted somewhere in the project but not independently confirmed |
| **[TO BE COLLECTED]** | Awaiting data from execution of the research |
| **[REQUIRES EXPERIMENT]** | Cannot be written until the corresponding experiment runs |
| **[SOURCE VERIFICATION REQUIRED]** | A citation whose exact details must be confirmed against the source |



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```



# Declaration {-}

[TO BE COMPLETED — insert the declaration of originality in the wording required by institutional regulations. Confirm whether a separate disclosure of generative-AI assistance in preparing the manuscript is required; if so, that disclosure must be made accurately and completely.]

&nbsp;

Signed: ______________________________    Date: ______________




```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```



# Approval and Certification {-}

[TO BE COMPLETED — insert the approval or certification page in the form required by the institution. No approval statement, name, signature or date has been supplied in this document, because none has been obtained.]

&nbsp;

| Role | Name | Signature | Date |
|---|---|---|---|
| Supervisor | [TO BE COMPLETED] | | |
| Internal examiner | [TO BE COMPLETED] | | |
| External examiner | [TO BE COMPLETED] | | |
| Head of department | [TO BE COMPLETED] | | |




```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```



# Acknowledgments {-}

[TO BE COMPLETED — to be written by the candidate.]




```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```


# Abstract {-}

**[DRAFT — the results sentences are provisional and must be rewritten once Chapters 6 and 7 are executed. They are written here as structural placeholders and contain no figures.]**

Model Context Protocol (MCP) has substantially reduced the cost of connecting large language models to health information systems. Servers exposing national health management information systems, clinical data repositories and terminology services to AI agents can now be built by a single developer in a few thousand lines of code. The security model has not kept pace. Such servers characteristically authenticate to backend systems with a single credential, register every capability for any client that can reach them, do not carry the identity of the human on whose behalf the agent acts, and retain no record of what was accessed. Where the backend enforces per-user authorization, organizational scoping and its own audit trail — as DHIS2 instances and FHIR servers do — the mediating server collapses those controls into the permissions of one service account and severs the audit chain, at precisely the boundary at which a non-deterministic and prompt-injectable actor is introduced.

This thesis designs, implements and evaluates a governance and security mediation layer intended to reconstruct those properties at the agent boundary. The research follows Design Science Research. Its distinguishing methodological feature is the availability of a genuine baseline: an existing, functioning sixty-one-tool MCP server spanning DHIS2, HL7 FHIR R5 and Nepal's Open Concept Lab terminology service, built in good faith by the candidate and subsequently found — by source inspection — to contain no authorization layer, no audit capture, no policy enforcement point and no data minimization. This artifact is frozen as the baseline condition (v0) and compared against the same system with the governance layer applied (v1), using an adversarial evaluation suite authored and frozen before implementation began.

The proposed architecture specifies identity propagation, a separated policy decision and enforcement point, risk-tiered tool authorization, a response gate performing task-bounded minimization, structural separation of retrieved data from agent instruction, human-approval gating for consequential operations, and an append-only audit sink recording both permitted and denied interactions. Four demonstration use cases exercise distinct control paths across aggregate analytics, individual clinical retrieval, terminology mapping under an embedded-instruction probe, and a governed write.

Evaluation compares the two versions across control effectiveness, added latency, false-positive blocking of legitimate operations, mediation coverage and audit completeness. **[REQUIRES EXPERIMENT — insert the effectiveness result, the cost result, and the specification-limitation finding once Phases 6–8 are complete. Do not draft numbers here in advance.]**

The thesis contributes a threat characterization of the AI-agent-to-health-system mediation boundary instantiated against a working implementation; a reference architecture positioned as an exaptation of established security controls into a domain where their existing formulations do not straightforwardly apply; an open and re-runnable adversarial evaluation suite for MCP-based health integrations; comparative empirical evidence of both the effectiveness and the operational cost of the proposed controls; and a register of controls that the protocol as specified does not permit to be enforced.

**Word count:** [REQUIRES MY DATA]

---

## Keywords {-}

health information interoperability · Model Context Protocol · AI agents · large language models · DHIS2 · HL7 FHIR · zero trust architecture · data minimization · auditability · prompt injection · design science research · digital health governance · Nepal

---



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```


# List of Figures {-}

Every figure below is an original work by the candidate unless a source is stated. No figure is attributed to a source it did not come from.

| # | Title | Purpose | Ch. | Status |
|---|---|---|---|---|
| 1.1 | The digital health ecosystem under study | Situate DHIS2, FHIR, OCL and the counselling program as coexisting systems | 1 | To draw |
| 1.2 | Loss of security properties at the agent boundary | Show the four properties (authorization, minimization, agency bounding, audit) and where each is lost | 1 | To draw |
| 2.1 | MCP architecture: host, client, server, transport | Establish protocol vocabulary. *Adapted from the MCP specification; adaptation stated in caption* | 2 | To draw |
| 2.2 | SMART on FHIR authorization flow as comparator | Establish the nearest existing solution. *Adapted from SMART App Launch IG* | 2 | To draw |
| 3.1 | Research design: DSRM phases mapped to chapters | Show the process model instantiation | 3 | To draw |
| 3.2 | Baseline–treatment evaluation design (v0 vs v1) | Show the comparative logic and the frozen-suite sequencing | 3 | To draw |
| 4.1 | System actors and trust relationships | Identify every principal and what each is trusted for | 4 | To draw |
| 4.2 | Threat model: STRIDE adapted to the agent boundary | Map threat classes to components | 4 | To draw |
| 4.3 | Tool risk tiers over the implemented surface | Show T0–T3 partition of the sixty-one tools | 4 | To draw |
| 5.1 | Proposed reference architecture | Principal technical contribution | 5 | Drafted in text |
| 5.2 | Trust boundaries and data flows | Show the three boundaries and what crosses each | 5 | Drafted in text |
| 5.3 | Authentication and identity propagation flow | Sequence diagram: user → agent → MCP → backend | 5 | To draw |
| 5.4 | Authorization decision flow (PDP/PEP) | Sequence diagram of a policy decision | 5 | To draw |
| 5.5 | Response gate: minimization and provenance tagging | The component omitted by comparable designs | 5 | To draw |
| 5.6 | Human approval flow for T3 operations | Show suspension, surfacing and assent capture | 5 | To draw |
| 5.7 | Audit record structure and capture points | Show what is recorded and where | 5 | To draw |
| 6.1 | Prototype component structure | Map architecture components to Python modules | 6 | To draw |
| 6.2 | Middleware interception point in FastMCP | Show how mediation is achieved without per-tool modification | 6 | To draw |
| 7.1 | Adversarial results: v0 vs v1 by threat class | Principal evaluation figure | 7 | [REQUIRES EXPERIMENT] |
| 7.2 | Added latency distribution by tool tier | Cost evidence | 7 | [REQUIRES EXPERIMENT] |
| 7.3 | Audit completeness: mediation layer vs backend-only | Evidence for accountability construct | 7 | [REQUIRES EXPERIMENT] |
| 8.1 | Positioning against existing approaches | Comparison with SMART on FHIR and conventional gateways | 8 | To draw |

---



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```


# List of Tables {-}

| # | Title | Ch. | Status |
|---|---|---|---|
| 1.1 | Conventional API client versus LLM agent | 1 | Complete |
| 1.2 | Research questions mapped to objectives and chapters | 1 | Complete |
| 2.1 | Comparison of interoperability approaches for agent access | 2 | Skeleton |
| 2.2 | Literature gap analysis | 2 | Complete (provisional) |
| 2.3 | Normative instruments and their applicability to the study context | 2 | Complete |
| 3.1 | DSRM phases, methods and outputs | 3 | Complete |
| 3.2 | Evaluation design summary (FEDS positioning) | 3 | Complete |
| 4.1 | System actors and authority | 4 | Complete |
| 4.2 | Functional requirements | 4 | Partial |
| 4.3 | Non-functional requirements | 4 | Partial |
| 4.4 | Security requirements | 4 | Complete |
| 4.5 | Privacy and governance requirements | 4 | Complete |
| 4.6 | Risk scoring rubric | 4 | Complete |
| 4.7 | Threat register | 4 | Partial — 12 of ≥20 threats drafted |
| 4.8 | Tool risk tiers | 4 | Complete |
| 5.1 | Architecture components and responsibilities | 5 | Complete |
| 5.2 | Security requirement to control to framework mapping | 5 | Complete |
| 5.3 | Control posture by tool tier | 5 | Complete |
| 5.4 | Audit record fields | 5 | Complete |
| 6.1 | Technology stack | 6 | Complete |
| 6.2 | Implemented tool inventory (v0) | 6 | Complete |
| 6.3 | Governance components: implemented / designed / future | 6 | Complete |
| 6.4 | Specification-limitation register | 6 | [REQUIRES EXPERIMENT] |
| 7.1 | Adversarial scenario catalog | 7 | Structure complete; results pending |
| 7.2 | Security results: v0 vs v1 | 7 | [REQUIRES EXPERIMENT] |
| 7.3 | Latency by tool tier | 7 | [REQUIRES EXPERIMENT] |
| 7.4 | False-positive analysis | 7 | [REQUIRES EXPERIMENT] |
| 7.5 | Mediation coverage | 7 | [REQUIRES EXPERIMENT] |
| 7.6 | Audit completeness | 7 | [REQUIRES EXPERIMENT] |
| 8.1 | Research questions and the evidence answering them | 8 | Conditional |
| 8.2 | Comparison with existing approaches | 8 | Complete |
| 9.1 | Contributions and their durability | 9 | Complete |
| 9.2 | Limitations and their consequences for interpretation | 9 | Complete |



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```


# List of Abbreviations {-}

| Term | Expansion |
|---|---|
| ABAC | Attribute-Based Access Control |
| AI | Artificial Intelligence |
| AI RMF | AI Risk Management Framework (NIST) |
| ANC | Antenatal Care |
| API | Application Programming Interface |
| CI | Continuous Integration |
| CISA | Cybersecurity and Infrastructure Security Agency (United States) |
| DE | Data Element (DHIS2) |
| DHIS2 | District Health Information Software 2 |
| DPIA | Data Protection Impact Assessment |
| DSR | Design Science Research |
| DSRM | Design Science Research Methodology |
| EHR | Electronic Health Record |
| ETA | Electronic Transactions Act, 2063 (Nepal) |
| FEDS | Framework for Evaluation in Design Science |
| FHIR | Fast Healthcare Interoperability Resources (HL7) |
| GDPR | General Data Protection Regulation (EU 2016/679) |
| HIPAA | Health Insurance Portability and Accountability Act (United States) |
| HIS | Health Information System |
| HL7 | Health Level Seven International |
| HMIS | Health Management Information System |
| ICD-11 | International Classification of Diseases, 11th Revision |
| IG | Implementation Guide (FHIR) |
| IPA | Individual Privacy Act, 2075 (Nepal) [SOURCE VERIFICATION REQUIRED] |
| ISO/IEC | International Organization for Standardization / International Electrotechnical Commission |
| JWKS | JSON Web Key Set |
| LLM | Large Language Model |
| LMIC | Low- and Middle-Income Country |
| MCP | Model Context Protocol |
| MoHP | Ministry of Health and Population (Nepal) |
| MoSCoW | Must / Should / Could / Won't (prioritization) |
| NIST | National Institute of Standards and Technology (United States) |
| OCL | Open Concept Lab |
| OIDC | OpenID Connect |
| OWASP | Open Worldwide Application Security Project |
| PDP | Policy Decision Point |
| PEP | Policy Enforcement Point |
| PHI | Protected Health Information |
| PRISMA | Preferred Reporting Items for Systematic Reviews and Meta-Analyses |
| RBAC | Role-Based Access Control |
| REST | Representational State Transfer |
| RQ | Research Question |
| SDLC | Software Development Life Cycle |
| SMART | Substitutable Medical Applications, Reusable Technologies |
| SNOMED CT | Systematized Nomenclature of Medicine — Clinical Terms |
| SSDF | Secure Software Development Framework (NIST SP 800-218) |
| SSRF | Server-Side Request Forgery |
| STRIDE | Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege |
| TEI | Tracked Entity Instance (DHIS2) |
| TLS | Transport Layer Security |
| UID | Unique Identifier (DHIS2) |
| WHO | World Health Organization |

---



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```


# Chapter 1 — Introduction

## 1.1 Background

Health information systems in low- and middle-income countries are plural by construction rather than by accident. A national health management information system aggregates routine service statistics from facilities; clinical systems hold longitudinal patient records; terminology services mediate semantic comparability between them; and a long tail of program-specific applications operates alongside all three, often serving populations that the national systems reach imperfectly.

Nepal exemplifies this pattern. The national HMIS is built on DHIS2, the open-source platform used as the national health information system in more than eighty countries. Clinical data is increasingly exposed through HL7 FHIR, the current generation of health data exchange standards. A national terminology service, hosted on Open Concept Lab infrastructure at `ocl.hmis.gov.np`, publishes SNOMED CT, ICD-11 and a set of Nepali national dictionaries covering medicines, recording and reporting metadata, indicators, facilities and administrative divisions. Program-level systems — including the maternal-health counselling program that provides this study's operational grounding — sit on top of these, holding data of a specificity and sensitivity that the aggregate national picture does not.

Interoperability research and practice in this setting has concentrated, appropriately, on moving data between such systems: REST APIs, FHIR resources and profiles, mediation engines, mapping and transformation pipelines, and terminology services to make codes comparable across boundaries. That work assumes a particular kind of consumer — a software application, integrating against a documented contract, whose behavior is determined by its own source code and is therefore inspectable, testable and fixed at the time of deployment.

### 1.1.1 A different kind of consumer

Large language models have introduced a consumer that does not fit this assumption. An AI agent does not integrate against a fixed contract at development time. It discovers available capabilities at runtime, selects among them according to instructions expressed in natural language, and composes sequences of calls that no developer specified. Its behavior is determined not by code but by text — and by text arriving from multiple sources of differing trustworthiness.

Model Context Protocol was introduced to standardize this discovery-and-invocation surface. An MCP server exposes *tools* (invocable operations), *resources* (retrievable context) and *prompts* (reusable workflows) to any conformant client, so that an AI application need not implement a bespoke integration for every system it must reach. Adoption in healthcare has been rapid, and the reason is straightforward: the marginal cost of exposing a health system to an AI assistant fell to a level a single developer could bear.

### 1.1.2 The artifact that grounds this study

That claim is not made abstractly. It is demonstrated by the artifact this research takes as its object of study.

The candidate implemented an MCP server exposing three health systems to AI clients: a DHIS2 instance, a FHIR R5 server, and Nepal's Open Concept Lab. The implementation comprises sixty-one registered tools, four resources and six prompts across approximately 3,500 lines of Python, with a test suite, continuous integration, containerisation, and both local and remote transports. It was built by one person. It works.

| Connector | Tools | Operations |
|---|---:|---|
| DHIS2 | 13 | Connection, metadata discovery, organizational units, datasets, programs, aggregate analytics, tracker events and enrolments — read-only |
| FHIR R5 | 11 | Connection, capability discovery, generic search, read, create, update, patch, delete, `$validate`, `Patient/$everything`, bundle export |
| Terminology (OCL) | 37 | System, organizations, sources, collections, concept search and lookup, mappings, translation, validation, unified search, lexical similarity services — read-only |

Building the connection was the easy part. What follows is an account of what was not built, why its absence matters more than the connection's presence, and what it would take to remedy.

## 1.2 The interoperability problem restated for agents

Traditional interoperability answers the question *how do two systems exchange data*. Agent-mediated access raises four further questions that traditional mechanisms were never designed to answer:

1. **On whose authority** is this data being retrieved?
2. **How much** of it does the requesting task actually require?
3. **What prevents** the retrieved data from redirecting the agent's subsequent behavior?
4. **What record survives** that allows the organization to reconstruct what happened?

These are not exotic questions. Health information systems already answer them internally. DHIS2 enforces per-user sharing settings, role assignments and organizational-unit scoping, and maintains its own audit trail. FHIR servers support the SMART on FHIR authorization framework, scoped access tokens, and the `AuditEvent` resource. The systems possess the properties. The problem is what happens to those properties at the agent boundary.

## 1.3 The rise of AI agents and the Model Context Protocol

MCP standardizes the interface between an AI application and external capabilities. In its architecture, a *host* application embeds one or more *clients*, each maintaining a session with a *server* that exposes tools, resources and prompts over a defined transport. The protocol's contribution is genuine: it replaces the combinatorial problem of integrating every AI application with every system by a linear one, in which each system is exposed once.

The protocol's authorization provisions have developed since initial release, converging on transport-level authentication using an OAuth 2.1 resource-server pattern. **[SOURCE VERIFICATION REQUIRED — cite the exact specification revision, dated, that this thesis builds against, and characterize its authorization provisions from the specification text rather than from secondary description.]**

What the specification addresses is whether a client may establish a session with a server. What it does not address — and what this thesis is about — is what happens after that session is established: whether a particular acting human may invoke a particular tool, how much data that tool should return, whether the returned data can influence what happens next, and what record is kept.

## 1.4 The security and privacy problem

Four properties are lost when access to a health system is mediated by an agent through a server built in the conventional manner.

### 1.4.1 Authorization collapses to a single principal

An MCP server holds credentials for its backend. Every request it makes is presented to that backend as one principal, regardless of which human initiated the interaction. Per-user authorization implemented correctly in the backend ceases to have effect: DHIS2's sharing rules and organizational-unit scoping, and a FHIR server's SMART scopes, all evaluate against the service account rather than the person.

The severity depends on how that account is privileged. In the deployment documented in the candidate's use-case analysis, the account was the instance superuser, against a program holding **19,699 enrolled maternal-health records** including names, contact details, addresses, geographic coordinates, HIV and tuberculosis status, and obstetric histories — while the server's DHIS2 tool surface was entirely read-only and required none of that authority.

### 1.4.2 Least privilege is not expressible

The protocol provides no standard means to state that a given acting user may invoke aggregate analytics but not individual record retrieval, or may read but not write. In the absence of such expression, the operative privilege is the union of everything the service credential permits and every tool the server registers. Saltzer and Schroeder's (1975) least-privilege principle has no point of application.

### 1.4.3 Disclosure is unbounded by the task

A tool such as `Patient/$everything` returns a complete clinical record. A task requiring an estimated delivery date and two outstanding protocol items receives — and places into a model's context window, from which it may be summarized, transmitted or retained — the entire record. Neither the GDPR data-minimization principle (Art. 5(1)(c)) nor the HIPAA minimum-necessary standard has an enforcement point at which to act, because no component in the path is responsible for deciding what the task actually needed.

### 1.4.4 The audit chain breaks semantically

The backend records that a service account read a resource. It cannot record which human, acting through which agent, pursuing which task, caused that read; whether an authorization decision was made; or under what rule. The distinction is not pedantic. For a class of actor whose behavior is non-deterministic and whose instructions may originate in the data it retrieves, accountability requires precisely the information that is lost.

### 1.4.5 Why this is not conventional API security

**Table 1.1 — Conventional API client versus LLM agent**

| Property | Conventional API client | LLM agent via MCP |
|---|---|---|
| Caller intent | Fixed in code; reviewable and testable | Determined at runtime by natural-language input |
| Source of instruction | The application's own logic | Any text in the context window, **including retrieved clinical data** |
| Call sequence | Deterministic and reproducible | Emergent; not reproducible across runs |
| Confused-deputy exposure (Hardy, 1988) | Bounded — the deputy's behavior is fixed | Unbounded — the deputy can be persuaded by its inputs |
| Meaning of an audit entry | "Application X read resource Y" | "Something caused resource Y to be read" — intent unrecoverable unless captured at the boundary |

The final row has a concrete instantiation in the studied context. The counselling program stores call remarks and counsellor suggestions in free-text `LONG_TEXT` fields, written by humans in mixed English and Romanised Nepali. To an agent, that text is indistinguishable in kind from its own instructions. **The clinical record is itself an injection surface.** No amount of transport security, credential rotation or rate limiting addresses this, because the attack arrives inside legitimately authorized, correctly transmitted, clinically genuine data.

## 1.5 Research gap

The reviewed literature addresses health-system interoperability for deterministic clients, and AI-security risk at the level of general frameworks and model-level behavior. It indicates limited empirical work on the architectural boundary between the two: how per-user authorization, task-bounded disclosure and semantically complete auditability from an existing health information system can be preserved when access is delegated to an autonomous agent, and limited comparative evaluation of such controls against a working implementation.

This statement is provisional pending the search protocol executed in Chapter 2, and is restated there in the form the evidence supports. **The thesis does not assert at any point that the problem is unaddressed in the literature.** Model Context Protocol is approximately two years old and its surrounding ecosystem develops continuously; adjacent work should be expected and is actively sought.

## 1.6 Problem statement

> Health information systems implement per-user authorization, scoping and audit that are not preserved when access is mediated by an autonomous AI agent through a Model Context Protocol server. The protocol standardizes capability discovery and invocation but does not address per-tool authorization, task-bounded disclosure, resistance to instructions embedded in retrieved data, or semantically complete accountability. No established architectural pattern reconstructs these properties at the agent boundary, and there is limited empirical evidence of the effectiveness or the operational cost of doing so.

## 1.7 Research questions

**Main research question**

> How can a Model Context Protocol mediation layer preserve the authorization, data-minimization and auditability properties of underlying health information systems when access is delegated to autonomous AI agents, and at what cost to functionality and performance?

Two constructions are deliberate. *Preserve* establishes a measurable comparison against a defined baseline rather than an absolute security claim, which could not be substantiated. *At what cost* obliges a trade-off analysis.

**Sub-questions**

- **RQ1** What threat classes arise at the AI-agent-to-health-system mediation boundary, and how do they differ from those in conventional health-system API integration?
- **RQ2** What architectural components are required to re-establish per-user authorization, least privilege, task-bounded disclosure and semantically complete audit at that boundary, across heterogeneous backends?
- **RQ3** To what extent can those components be implemented within the constraints of the Model Context Protocol as specified, and where does the protocol prevent or weaken enforcement?
- **RQ4** How effectively does the implemented layer prevent unauthorized access, scope escalation, over-retrieval, unauthorized modification and injection-mediated instruction, relative to the unhardened baseline?
- **RQ5** What latency, functional-coverage and false-positive costs does the governance layer impose?
- **RQ6** To what extent does the architecture generalize beyond the studied backends, and what are its boundary conditions in low-resource national health systems?

## 1.8 Research objectives

**General objective.** To design, implement and evaluate a governance and security mediation layer for Model Context Protocol access to digital health systems, which preserves the authorization, data-minimization and auditability properties of underlying DHIS2, FHIR and terminology services, and to characterize both its effectiveness and its operational cost against an unhardened baseline of the same system.

**Table 1.2 — Research questions mapped to objectives, methods and chapters**

| RQ | Objective | Method | Output | Ch. |
|---|---|---|---|---|
| RQ1 | **O1** Characterize the threat surface of the existing implementation | Adapted STRIDE; OWASP LLM Top 10 and NIST AI RMF mapping | Threat register (≥20 threats) | 4 |
| RQ1,2 | **O2** Derive requirements from threats, law and documented use cases | MoSCoW prioritization with bidirectional traceability | Requirements catalog | 4 |
| RQ2 | **O3** Design the reference architecture | DSR artifact construction | Architecture specification; 8–10 figures | 5 |
| RQ3 | **O4** Implement as enforcing middleware | Prototype development; continuous limitation recording | Code; ≥90% mediation coverage; limitation register | 6 |
| RQ4 | **O5** Construct and execute the adversarial suite against v0 and v1 | ≥30 scenarios, frozen before implementation | Results matrix | 7 |
| RQ5 | **O6** Measure latency and false-positive cost | ≥100 paired invocations per tier; ≥40 legitimate operations | Distributions; FP rate | 7 |
| RQ6 | **O7** *(optional)* Structured expert assessment | 3–5 practitioners | Qualitative synthesis | 7,8 |

O7 is formally designated as the descoping candidate. Objectives O1–O6 constitute a complete and defensible study without it.

## 1.9 Scope and delimitations

**In scope.** The mediation boundary between MCP client and DHIS2, FHIR R5 and OCL backends; the sixty-one implemented tools as the concrete object of study; controls for identity propagation, tool-level authorization, backend credential scoping, response minimization, structured audit, human-approval gating and injection-resistant response handling; threat modeling and adversarial evaluation of those controls; read paths across all three connectors and one narrow validated write path.

**Out of scope.** Model training, fine-tuning or any model-internal defense — this research governs the boundary, not the model. Clinical validity of agent output. Autonomous clinical action, diagnosis or treatment recommendation. Production hardening including hardware key management, SIEM integration, network segmentation and disaster recovery, which are designed but not implemented. Replacement of any existing health information system. Formal certification or compliance attestation of any kind. **Deployment to, or evaluation against, the live production instance** — an ethics boundary rather than a scoping preference, addressed in §3.8.

## 1.10 Significance

**For practice.** MCP servers exposing health data are being built now, in numbers, largely without the controls this thesis specifies. A reference architecture and an executable evaluation suite give implementers something to build against and to test with.

**For the protocol.** The specification-limitation register (RQ3) documents controls that cannot be enforced within the protocol as specified. This is directly useful to protocol development and is reported as a finding rather than as an implementation shortcoming.

**For health systems in low-resource settings.** The systems studied — DHIS2, FHIR, OCL — are the systems on which a substantial proportion of the world's public health data infrastructure runs. Governance patterns that assume commercial EHR infrastructure and dedicated security staffing transfer poorly. This research addresses the configuration that actually predominates.

**For research method.** The availability of a genuine, good-faith baseline artifact lacking the property under investigation is uncommon in design-science work, and permits a comparison that is not against a strawman.

## 1.11 Limitations

Stated in summary here and revisited in §8.6 and §9.5.

The study examines a single implementation over three backends in one national context, and generalizes analytically rather than statistically. It builds against a specification revised during candidature, so all findings are version-dated. Adversarial evaluation demonstrates resistance to a tested attack set and can never establish absence of vulnerability. All agent-behavior findings are conditioned on a specific model and client version. Synthetic data constrains ecological validity, most acutely for indirect injection, where authentic clinical free text is the realistic vector. There is no production deployment. If the optional expert assessment proceeds, three to five participants is indicative and not representative. Finally, the terminology similarity tooling in the baseline is lexical rather than semantic, as the implementation's own documentation states and as this thesis restates wherever those tools are discussed.

## 1.12 Organization of the thesis

**Chapter 2** reviews the literature across health interoperability, DHIS2 and FHIR, Model Context Protocol, AI agents in healthcare, AI security frameworks and health cybersecurity, and states the gap in evidence-based terms. **Chapter 3** presents the design-science methodology, the baseline–treatment evaluation design, and the ethical framework. **Chapter 4** derives requirements and presents the threat register. **Chapter 5** presents the proposed architecture — the principal technical contribution. **Chapter 6** documents the prototype, separating what is implemented from what is designed. **Chapter 7** reports the evaluation. **Chapter 8** discusses the findings against the literature and the research questions. **Chapter 9** concludes and identifies future research.



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```


# Chapter 2 — Literature Review

> **CHAPTER STATUS: STRUCTURED SKELETON.**
> This chapter is written to the depth that verifiable primary sources support. Specifications, standards and framework documents are cited directly and are reliable. **Peer-reviewed empirical literature is not cited here, because it has not yet been systematically searched.** Every location requiring such evidence is marked. Populating them is Stage 3 (Phase 2 of the research design, §3.5) and is the single largest remaining writing task.
>
> This is a deliberate methodological choice, not an omission of convenience. Fabricating plausible-looking citations would be undetectable to a casual reader and fatal on examination.

---

## 2.1 Review scope and search protocol

### 2.1.1 Objectives of the review

The review establishes: (a) the state of health-system interoperability practice and the client model it assumes; (b) the technical foundations of DHIS2, FHIR and terminology services relevant to agent mediation; (c) the Model Context Protocol as specified, including its authorization provisions and their limits; (d) the security and governance frameworks applicable to agentic access; (e) the normative instruments governing health data in the study jurisdiction and in comparative jurisdictions; and (f) the boundary between (a) and (d), where the gap is located.

### 2.1.2 Search protocol

**[TO BE EXECUTED — Stage 3.]** The protocol below is specified in advance so that it is reproducible and so that the review cannot be retrofitted to the conclusion.

| Element | Specification |
|---|---|
| **Databases** | PubMed / MEDLINE; Scopus; IEEE Xplore; ACM Digital Library; Web of Science; Google Scholar (for coverage checking only, not as a primary source) |
| **Grey literature** | Protocol specifications, standards documents, framework publications and national legal instruments, admitted under the criteria in §2.1.3 |
| **Date range** | 2015–present for interoperability and health cybersecurity; **2023–present for MCP, agentic AI and LLM security**, reflecting the field's age |
| **Languages** | English; Nepali for national legal and policy instruments |
| **Search strings** | To be recorded verbatim in Appendix A, including database-specific syntax and date of execution |
| **Screening** | Title/abstract screening, then full text; PRISMA 2020 flow diagram (Page et al., 2021) |
| **Extraction** | Structured form recording: problem addressed, client model assumed, controls proposed, evaluation method, evidence strength, and gap relevance |
| **Re-execution** | The MCP and agentic-AI searches are re-run in the final month of candidature (risk R-02) |

Indicative search concepts, to be combined with Boolean operators and database-specific controlled vocabulary:

```
(interoperability OR "health information exchange" OR FHIR OR HL7 OR DHIS2)
  AND ("large language model" OR LLM OR "AI agent" OR "agentic" OR
       "Model Context Protocol" OR "tool use" OR "function calling")

("prompt injection" OR "indirect prompt injection" OR "excessive agency" OR
 "confused deputy") AND (health* OR clinical OR medical OR "patient data")

("zero trust" OR "least privilege" OR "data minimi[sz]ation" OR
 "audit log*" OR "access control") AND (LLM OR "AI agent" OR MCP)
```

### 2.1.3 Inclusion of grey literature

The review admits non-peer-reviewed sources under stated criteria, because in this field the authoritative sources are frequently not peer-reviewed. Protocol specifications, standards, and national legal instruments *are* the primary sources for what a protocol requires or what a law provides; a peer-reviewed paper describing them is secondary. Admitted where the source is: (i) the authoritative publisher of the artifact described (HL7 for FHIR; the MCP maintainers for MCP; NIST for NIST frameworks; the Nepal Law Commission for Nepali statute); (ii) publicly retrievable and version-identifiable; and (iii) cited for what it specifies rather than for empirical claims.

**Vendor marketing material, undated blog posts and non-attributable secondary summaries are excluded.** Where an idea originates in grey literature but has entered general technical usage — the term *prompt injection* being the salient example — the review will trace and cite the original source, and will state its grey-literature status. **[SOURCE VERIFICATION REQUIRED — identify and verify the originating publication for the term "prompt injection" before citing it.]**

---

## 2.2 Digital health interoperability

### 2.2.1 The interoperability problem and its levels

**[REQUIRES STAGE 3 — establish the standard levels-of-interoperability framing (technical, syntactic, semantic, organizational) from a citable source rather than from general usage. Candidate sources include HIMSS and ISO definitions; verify current formulations and cite precisely.]**

The distinction that matters for this thesis is between **semantic** interoperability — the concern of the terminology layer, and the reason the studied implementation includes an OCL connector — and what might be called **authority** interoperability: whether the permissions and accountability structures of one system survive transmission to another. The literature treats the former extensively. The latter is treated primarily in the context of federated identity and consent management, and, this review argues, not at all in the context of agent mediation.

### 2.2.2 DHIS2

DHIS2 is an open-source health management information system platform, used as the national HMIS in a large number of countries. **[REQUIRES STAGE 3 — cite the current authoritative figure for national deployments from DHIS2's own documentation or a peer-reviewed source; do not use the round number in general circulation without verification.]**

Architecturally, the features relevant to this research are:

- **The Web API.** A comprehensive REST interface covering metadata, data values, analytics and tracker domains. This is the surface the studied implementation consumes.
- **Metadata model.** Data elements, indicators, datasets, programs, category combinations, and the organizational-unit hierarchy. Identifiers are opaque UIDs, which is why the implementation includes name-to-UID resolution — a design decision with security consequences examined in §4.4.
- **The organizational-unit hierarchy.** The principal scoping mechanism. A user's data access is bounded by their assigned organizational units. **This is the property that agent mediation collapses**, and its preservation is a core requirement in §4.5.
- **Sharing and access control.** Per-object sharing settings with user and user-group granularity, plus role-based authorities. In the studied program, sharing is configured to a named counsellor user group with public access set to none — an appropriately restrictive configuration that a superuser service credential entirely bypasses.
- **Tracker.** Tracked entity instances, enrolments, program stages and events — the individual-level data model. The studied counselling program uses five stages and 160 data elements over 19,699 enrolled entities.
- **Analytics.** Pre-aggregated query surface, returning aggregate values. Its aggregate nature is what places the analytics tools in the T1 risk tier in §4.8.
- **Audit.** DHIS2 maintains audit records; their granularity and the identity they record are examined in §7.6 as the comparator for the accountability-completeness construct.

**[REQUIRES STAGE 3 — peer-reviewed literature on DHIS2 implementation, data quality and interoperability, particularly in LMIC contexts. This body of work exists and is substantial; it must be reviewed properly rather than gestured at.]**

### 2.2.3 HL7 FHIR

FHIR is the current HL7 interoperability standard, structured around modular *resources* accessed through a RESTful API. Features relevant here:

- **Resources and the REST API.** Typed resources with defined search parameters; `Patient`, `Observation`, `Encounter`, `Condition`, `Immunization`, `Consent` and `Provenance` are directly relevant to the studied use cases.
- **Bundles and pagination.** Search returns bundles with continuation links; the implementation's client follows these, which creates an unbounded-retrieval risk addressed in §4.4.
- **Operations.** `$validate`, and notably `Patient/$everything`, which returns a patient's complete compartment. This single operation is the clearest instance of the disclosure problem in §1.4.3.
- **Profiles and implementation guides.** Constraint and extension mechanisms. The candidate's ecosystem includes a FHIR IG defining sixteen profiles, three CodeSystems including a tele-call consent system, and NamingSystems including one for counselling identifiers — the artifact that would permit cross-system identity resolution.
- **Security.** FHIR does not itself define an authorization model, delegating to external frameworks. The `AuditEvent` resource provides an audit representation; the `Consent` resource represents patient permissions. **Both exist in the candidate's ecosystem and neither is enforced by any component** — a finding that motivates requirements in §4.6.
- **SMART on FHIR.** The dominant delegated-authorization framework for FHIR applications, providing OAuth 2.0-based scoped access with defined scope syntax. **This is the nearest existing solution to the problem this thesis addresses and functions as its principal comparator (§8.4).**

**[SOURCE VERIFICATION REQUIRED — cite the specific FHIR release (R5) and the SMART App Launch IG version, both dated.]**

### 2.2.4 Terminology services

Semantic comparability requires shared terminology. The relevant infrastructure comprises international terminologies (SNOMED CT, ICD-11, LOINC), national and local dictionaries, and the mapping relationships between them. Open Concept Lab is an open-source terminology management platform; Nepal operates a national OCL instance publishing both international terminologies and national dictionaries.

For this thesis, terminology occupies an unusual position. It is the **least** sensitive data in the system — public, read-only, containing no personal information — and therefore the lowest governance priority. But it is a plausible **injection vector**: terminology concept descriptions are free text retrieved into an agent's context, and a compromised or maliciously authored concept description is a route by which instructions could enter. The architecture accordingly treats terminology as tier T0 for authorization purposes while subjecting it to the same response-gate provenance tagging as clinical data (§5.7).

### 2.2.5 Interoperability approaches compared

**Table 2.1 — Interoperability approaches and their assumed client model**

| Approach | Client model assumed | Authorization | Audit | Suits agent mediation? |
|---|---|---|---|---|
| Direct API integration | Fixed application | Backend-enforced, per service account | Backend | No — collapses per-user authority |
| Mediation engine (e.g. OpenHIM-class) | Fixed application | Channel-level | Mediator + backend | Partially — no per-tool or per-task granularity |
| SMART on FHIR | Registered, reviewed application | Delegated per-user, scoped | Backend `AuditEvent` | **Closest existing** — but presumes fixed client behavior |
| Conventional API gateway | Fixed application | Policy at gateway | Gateway | Partially — no response-side minimization, no injection model |
| **MCP (as specified)** | Any conformant client | Transport-level only | Not specified | **No — the gap this thesis addresses** |
| **Proposed layer (Ch. 5)** | Non-deterministic agent | Per-user, per-tool, per-task | Mediation-layer, semantically complete | Designed for it |

**[REQUIRES STAGE 3 — populate the mediation-engine row from primary documentation, and verify whether comparable agent-mediation work exists that should be added as a row.]**

---

## 2.3 Model Context Protocol

### 2.3.1 Architecture and primitives

**[SOURCE VERIFICATION REQUIRED — this section must be written from the current specification text at `modelcontextprotocol.io`, with the revision identifier and date recorded. The description below reflects the protocol's general structure and must be verified line by line before submission.]**

MCP defines a client–server architecture in which a *host* application instantiates *clients*, each maintaining a stateful session with a *server*. Servers expose three primitives:

- **Tools** — model-invocable operations with declared input schemas. The unit of action, and the unit at which this thesis proposes authorization.
- **Resources** — retrievable context addressed by URI, application-controlled rather than model-invoked.
- **Prompts** — reusable, parameterised workflow templates, user-selected.

The studied implementation registers sixty-one tools, four resources and six prompts, and supports both stdio (local) and streamable-HTTP (remote) transports. The transport distinction is security-relevant: a local stdio server inherits the desktop user's context, whereas a remote HTTP server is a network-reachable service requiring its own authentication.

### 2.3.2 Authorization provisions and their limits

**[SOURCE VERIFICATION REQUIRED — characterize the current authorization specification precisely, from the specification.]**

The essential analytical point for this thesis, to be substantiated against the specification text: the protocol's authorization provisions address **session establishment** — whether a client may connect to a server, and with what credentials. They do not address:

1. whether a *particular acting human* may invoke a *particular tool*;
2. how much data a tool response should contain relative to the task;
3. whether content returned by a tool may influence subsequent agent behavior;
4. what record of the interaction must be retained.

Items (1)–(4) are the subject matter of Chapters 5–7, and the extent to which each can be enforced within the specification is precisely RQ3.

### 2.3.3 Ecosystem and its security posture

**[REQUIRES STAGE 3 — survey published MCP servers exposing health data and characterize their security posture systematically. A structured survey of public MCP health servers would be a genuinely valuable and readily executable addition, and would strengthen the claim in §1.10 that such servers are "being built now, largely without these controls" — which is currently an assertion rather than a finding.]**

This is recommended as a discrete piece of empirical work. It is achievable within the review phase, requires no ethics approval, and would convert a rhetorical claim into evidence.

---

## 2.4 AI agents in healthcare

### 2.4.1 Capability literature

**[REQUIRES STAGE 3 — this body of literature is large and growing rapidly. The review must cover LLM performance on clinical tasks, documented failure modes including hallucination, and evaluation methodology. The critical analytical move for this thesis: note that this literature overwhelmingly evaluates *models*, and treats the access architecture around them as given. That observation is a load-bearing part of the gap statement in §2.8 and must be evidenced, not asserted.]**

### 2.4.2 Agentic systems and tool use

**[REQUIRES STAGE 3 — literature on tool-using agents, planning, and multi-step autonomy; and specifically on the security implications of granting models the ability to act rather than only to generate.]**

### 2.4.3 The boundary this thesis maintains

Throughout, this research distinguishes **AI-generated information** from **clinical decision-making or autonomous clinical action**. The prototype produces the former. No claim of clinical safety, decision support or diagnostic capability is made anywhere in this thesis, and a prototype functioning technically is not evidence of clinical safety. This boundary is a stated requirement (§4.6) rather than a disclaimer appended after the fact.

---

## 2.5 Security frameworks

Four frameworks are used analytically. The selection is deliberately constrained: an initial framing of this research considered fourteen candidate frameworks, and that number was reduced on the grounds that breadth of framework citation is not evidence of rigour and reads as padding.

### 2.5.1 NIST AI Risk Management Framework

NIST AI 100-1 (NIST, 2023) structures AI risk management around four functions: GOVERN, MAP, MEASURE and MANAGE. It is used here as the organising structure for AI-specific risk, and its functions map onto the artifact's layers: GOVERN to policy definition, MAP to the threat register (Ch. 4), MEASURE to the evaluation design (Ch. 7), and MANAGE to the enforcement and approval components (Ch. 5).

### 2.5.2 OWASP Top 10 for LLM Applications

The most widely adopted threat taxonomy specific to LLM applications, covering prompt injection, sensitive information disclosure, excessive agency and related classes. It is used as the threat taxonomy against which the register in §4.7 is mapped, ensuring the threat model is grounded externally rather than invented.

**[SOURCE VERIFICATION REQUIRED — the list has been revised since first publication. Cite the exact version and year used, and note that entry numbering differs between versions.]**

### 2.5.3 Zero Trust Architecture (NIST SP 800-207)

Rose, Borchert, Mitchell and Connelly (2020) specify zero trust as an architectural approach eliminating implicit trust and evaluating every access request individually, with an explicit separation between a policy decision point and a policy enforcement point.

This is the **named justification for the central design decision** in Chapter 5. It also frames the thesis's principal analytical extension: zero trust presumes a subject whose identity and attributes can be established and whose intent, once authenticated and authorized, is stable for the duration of a request. An agent's intent is not stable, because it can be rewritten by the data returned by the very request being authorized. §5.7 argues that this is why response-side control is architecturally necessary rather than optional — an extension of zero trust rather than an application of it.

### 2.5.4 SMART on FHIR as comparator

Treated as the nearest existing solution rather than as background. The comparison in §8.4 must answer directly: *if SMART on FHIR already provides delegated, scoped, per-user authorization for FHIR, why is it not sufficient?* The anticipated answer, to be substantiated: SMART authorises a **registered application whose behavior is fixed and reviewable**, scopes are resource-type-granular rather than task-granular, it addresses only FHIR and not the heterogeneous multi-backend case, and it contains no response-side minimization and no model of instruction-bearing data. Each of these must be verified against the specification rather than assumed.

### 2.5.5 Frameworks considered and set aside

For transparency, and to pre-empt the question: NIST CSF 2.0, NIST SSDF (SP 800-218), ISO/IEC 27001, ISO/IEC 27701, ISO/IEC 42001 and ISO/IEC 23894 were each considered. SSDF is cited once in §5.9 in respect of secure development practice. ISO/IEC 42001 and 23894 are cited in §2.6 as the standards-track counterparts to NIST AI RMF. The remainder are not used analytically, on the grounds that citing a framework without applying it is decorative.

**CISA** publishes relevant guidance — Secure by Design, the Zero Trust Maturity Model, cross-sector performance goals — but is a government agency rather than a standards body, and its publications are not peer-reviewed. Where used, specific named documents are cited; **"CISA" is not cited as a framework**. The acronym collision with ISACA's Certified Information Systems Auditor credential is noted, and the intended referent is stated explicitly at first use.

**AAISM** was considered and is not used analytically. **[SOURCE VERIFICATION REQUIRED — the acronym is understood to denote ISACA's Advanced in AI Security Management credential, introduced circa 2025. Verify the exact designation, issuing body, date, and whether a citable public body of knowledge exists.]** A professional certification's body of knowledge is a weak academic source, is frequently paywalled — making verification by an examiner impossible — and in this case appears to restate content available from NIST AI RMF and ISO/IEC 42001 as primary sources. Where the professional consolidation of AI security management is relevant, it is noted once in §2.6 and carried substantively by the standards.

---

## 2.6 Normative and legal instruments

**Table 2.3 — Normative instruments and their applicability**

| Instrument | Status in this study | Applicability to the study context |
|---|---|---|
| **Nepal Individual Privacy Act, 2075 (2018)** | **Primary — the law of the jurisdiction in which the studied systems operate and the data subjects reside** | Directly applicable **[SOURCE VERIFICATION REQUIRED — obtain the official Nepal Law Commission text; verify current status, health-data provisions, and any implementing regulations]** |
| **Electronic Transactions Act, 2063 (2008)** (Nepal) | Primary | **[SOURCE VERIFICATION REQUIRED]** |
| MoHP eHealth / HIS governance guidance | Primary if it exists | **[REQUIRES MY DATA — the candidate is far better placed to source this than a literature search is]** |
| **GDPR** (Regulation (EU) 2016/679) | Comparative reference; requirement source | **Limited** — engaged only via EU-resident data subjects. Plausibly relevant given documented diaspora service users (use case UC-22), which merits one honest paragraph and not a chapter |
| **HIPAA Security Rule** (45 CFR Part 164, Subpart C) | Comparative reference; requirement source | **Does not apply in Nepal.** Used as a well-specified international reference model for technical safeguards, and stated as such wherever cited |
| ISO/IEC 42001:2023; ISO/IEC 23894:2023 | Standards-track counterparts to NIST AI RMF | Voluntary; cited for AI management and risk vocabulary |

**Methodological position, stated once and adhered to throughout:** these instruments are used as **sources of design requirements**. The thesis does not assert compliance with, or certification under, any of them. Compliance is a determination made by a regulator or auditor about a deployed system in an organizational context, not a property a thesis can confer on an architecture.

The decision to anchor the normative analysis in Nepali law rather than in the more commonly cited American and European instruments is deliberate. The data subjects are Nepali; the systems run on Nepali infrastructure; the ministry is a stakeholder. A privacy analysis that examines HIPAA and GDPR while omitting the law that actually governs the data would be a visible weakness, and the alternative — designing against the applicable jurisdiction with HIPAA and GDPR as comparative reference models — is both more defensible and more original.

---

## 2.7 Health-sector cybersecurity

**[REQUIRES STAGE 3 — literature on healthcare cybersecurity: threat landscape, ransomware, insider threat, medical device security, and the specific challenges of low-resource settings. The analytical point to establish: this literature substantially predates agentic access as a threat surface, and its controls presume human or fixed-application actors.]**

Particular attention should be paid to work on **insider threat and inappropriate access to records**, since agent-mediated access is structurally closer to an insider-access problem than to a perimeter problem, and the audit and minimization literature from that tradition is directly relevant.

---

## 2.8 Synthesis and research gap

### 2.8.1 Gap analysis

**Table 2.2 — Literature gap analysis** *(provisional pending §2.1.2 execution)*

| Body of work | What it establishes | What it does not address | This research |
|---|---|---|---|
| DHIS2–FHIR interoperability and mediation | System-to-system exchange, mediation, mapping, transformation | Presumes a deterministic client integrating against a fixed contract | Extends the mediation pattern to a non-deterministic agent caller |
| SMART on FHIR / SMART App Launch | Delegated user authorization to a registered, reviewed application; scoped tokens | Client behavior is fixed and inspectable; an agent's is neither; single-backend; no response-side control | Adapts scope delegation where client behavior cannot be fixed in advance |
| MCP specification and its authorization revisions | Transport-level authentication; OAuth 2.1 resource-server pattern | Per-tool authorization, response minimization, audit obligation, injection resistance | Adds a policy, minimization and audit layer above transport authentication; documents where the specification constrains enforcement |
| OWASP LLM Top 10; NIST AI RMF; ISO/IEC 23894 | Names and structures the threat classes and risk functions | Domain- and technology-neutral; no reference architecture; no health-data instantiation | Instantiates the taxonomy against a concrete sixty-one-tool health surface with implemented, tested controls |
| LLMs in healthcare | Model capability, clinical accuracy, hallucination behavior | Evaluates *models*; the access architecture is largely assumed | Shifts the unit of analysis from model behavior to access architecture |
| Health-sector cybersecurity | Network, endpoint, ransomware, regulatory posture | Substantially predates agentic access as a threat surface | Adds the agent mediation boundary to the health threat model |
| Zero trust architecture | Per-request evaluation; PDP/PEP separation; no implicit trust | Formulated for subjects whose intent is stable once authorized | Applies and tests the decomposition where the subject's intent is rewritable by its own inputs |

### 2.8.2 Gap statement

> The reviewed literature addresses health-system interoperability for deterministic clients, and AI-security risk at the level of general frameworks and model-level behavior. It indicates limited empirical work on the architectural boundary between the two: specifically, how per-user authorization, task-bounded disclosure and semantically complete auditability from an existing health information system can be preserved when access is delegated to an autonomous agent, and limited comparative evaluation of such controls against a working implementation.

**[TO BE RESTATED after §2.1.2 is executed, in whatever form the evidence supports. If the search identifies work that substantially addresses this gap, the gap must be narrowed or the contribution repositioned — most plausibly onto the empirical evaluation and the specification-limitation findings, which stand independently. This possibility is anticipated in §3.9 and is not treated as a failure condition.]**

### 2.8.3 Positioning of the contribution

Following Gregor and Hevner's (2013) knowledge-contribution framework, this research is positioned as **exaptation**: known solutions — zero-trust policy decomposition, attribute-based authorization, data minimization, structured audit — extended to a new problem domain in which their existing formulations do not straightforwardly apply.

The positioning is deliberately modest. It concedes that the constituent mechanisms are not novel and locates the contribution in the extension, the instantiation and the evidence. It also supplies the direct answer to the anticipated challenge that the artifact is merely an API gateway with an audit log:

> A conventional gateway authorises a known client whose behavior is fixed. This layer authorises a non-deterministic caller whose instructions can be rewritten by the data it retrieves. That difference is what makes the response gate, the structural separation of data from instruction, and the semantically complete audit record architecturally necessary rather than incremental.



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```


# Chapter 3 — Research Methodology

## 3.1 Research paradigm

This research is conducted within a **design science** paradigm. Its purpose is not to describe or explain an existing phenomenon but to construct an artifact that addresses an identified problem, and to evaluate whether and at what cost it does so.

The epistemological position is pragmatic: knowledge is generated through building and evaluating, and the artifact's behavior under evaluation constitutes the evidence. This position carries a specific obligation, which this chapter discharges explicitly — because the researcher is also the builder, the evaluation must be designed to be capable of producing an unfavorable result, and must be constructed before the artifact it evaluates (§3.6.3).

## 3.2 Research design

The study follows the Design Science Research Methodology of Peffers, Tuunanen, Rothenberger and Chatterjee (2007), within the guidelines of Hevner, March, Park and Ram (2004). Contribution is positioned per Gregor and Hevner (2013). Evaluation is designed per Venable, Pries-Heje and Baskerville's (2016) FEDS framework. **[SOURCE VERIFICATION REQUIRED — confirm volume, issue and page numbers for all four references before submission.]**

### 3.2.1 Justification

DSR is selected rather than defaulted to, on four grounds.

1. **The output is an artifact addressing a field-observed problem.** This is DSR's definitional case rather than a stretched application.
2. **Hevner's relevance cycle is satisfied** by a documented operational problem in a real deployment, evidenced independently of this research in the candidate's prior use-case analysis and verifiable by source inspection of the implementation.
3. **The rigour cycle is satisfied** by grounding in named external frameworks — STRIDE (Shostack, 2014), OWASP Top 10 for LLM Applications, NIST AI RMF, NIST SP 800-207 — rather than in criteria invented for the study. This matters: a threat model constructed by the same person who builds the defense is circular unless its categories come from outside.
4. **DSR permits demonstration and evaluation without human subjects, randomisation or clinical outcome data**, none of which are obtainable in a master's timeframe.

### 3.2.2 Alternatives considered and rejected

An **experimental design** comparing agent behavior across conditions would require a participant sample and control of model non-determinism that cannot be achieved at this scale; it would be underpowered and an examiner would correctly identify this. A **survey** of implementer practice would describe the problem without addressing it. A **case study** would document the deployment without producing the artifact. **Action research** would require organizational embedding and an intervention cycle incompatible with the ethics position in §3.8.

## 3.3 The artifact and the unit of analysis

The unit of analysis is the **mediation boundary** — the interface between an MCP client and the backend health systems — and not the model, the agent, or the health systems themselves.

This delimitation is load-bearing. It means the research makes no claim about model behavior, clinical accuracy or health outcomes, and that findings are not invalidated by model improvement or degradation. What is claimed concerns the architecture around the model.

## 3.4 Baseline and treatment

The methodological core of this research, and the element that most distinguishes it from typical design-science studies.

### 3.4.1 A naturally occurring baseline

The candidate possesses a pre-existing, functioning artifact that lacks the property under investigation. This was established by source inspection rather than assumed:

- 61 registered tools across three connectors; 4 resources; 6 prompts.
- Present: environment-driven configuration, token and basic authentication to backends, connection pooling, retry, pagination, path-segment validation against SSRF and traversal, non-root containerisation, linting and continuous integration.
- **Absent: any authorization layer, policy decision point, agent or user identity propagation, audit capture, consent evaluation, response minimization, or injection control.** A search of the source tree for the corresponding terms returns only an HTTP retry logger.

The implementation was built as a sincere engineering artifact over an extended period, with security attention evidenced in its changelog (SSRF hardening, credential handling, container hardening). It was **not constructed in order to fail**. It was built the way the MCP ecosystem currently teaches, and subsequently found wanting on inspection.

### 3.4.2 Design

- **v0 (baseline)** — the implementation as it stands, frozen and git-tagged in Phase 1, and not modified thereafter.
- **v1 (treatment)** — v0 plus the governance layer specified in Chapter 5.
- **One evaluation suite, executed against both**, in an identical environment, against an identical model and client version, with both runs dated.

### 3.4.3 Why this matters

The characteristic weakness of design-science theses is the absence of a meaningful comparator: an artifact is built, demonstrated to function, and declared successful. Where a baseline is constructed for comparison, it is frequently a strawman built by the same researcher to be defeated.

Here the baseline is neither. It is a real system, built in good faith, that a reader can inspect. **This provenance is stated in the thesis because it is what makes the comparison meaningful**, and because concealing it — presenting v0 as a purpose-built control — would misrepresent the research.

## 3.5 Research phases

**Table 3.1 — DSRM phases, methods and outputs**

| Ph. | DSRM activity | Method | Output | Ch. | Est. |
|---|---|---|---|---|---|
| 1 | Problem identification and motivation | Source inspection; deployment analysis; **freeze and tag v0** | Problem statement; tagged baseline | 1 | 2 wk |
| 2 | *(Rigour cycle)* | Structured literature review per §2.1.2; PRISMA flow | Review; gap statement; search protocol | 2 | 6 wk |
| 3 | Define objectives of a solution | Requirements derivation from threats, law, and 42 documented use cases; MoSCoW | Requirements catalog with bidirectional traceability | 4 | 3 wk |
| 4 | *(Problem characterization)* | STRIDE adapted for agentic systems; OWASP and NIST AI RMF mapping; **scoring rubric fixed before scoring** | Threat register | 4 | 3 wk |
| 5 | Design and development *(design)* | Architecture specification; **adversarial suite authored and frozen** | Architecture; frozen suite | 5 | 4 wk |
| 6 | Design and development *(build)* | Middleware implementation; continuous limitation recording | Prototype; specification-limitation register | 6 | 6 wk |
| 7 | Demonstration and evaluation | Adversarial suite v0/v1; latency; false-positive; coverage; audit completeness | Results | 7 | 4 wk |
| 8 | Evaluation *(optional)* | Structured expert assessment, 3–5 practitioners | Qualitative synthesis | 7,8 | 3 wk |
| 9 | Communication | Analysis; discussion; **adversarial examiner-mode self-review** | Chapters 8–9; revisions | 8,9 | 4 wk |

Approximately 35 weeks including Phase 8; 32 without. **[REQUIRES MY DATA — actual submission deadline. This schedule is indicative.]**

## 3.6 Evaluation methodology

### 3.6.1 FEDS positioning

**Table 3.2 — Evaluation design summary**

| Dimension | Position | Rationale |
|---|---|---|
| Function | **Formative** during Phase 6; **summative** at Phase 7 | Continuous feedback during build; comparative judgment at the end |
| Paradigm | **Artificial** throughout | Naturalistic evaluation would require the live production instance, excluded on ethical grounds (§3.8) |
| Object | The artifact's security properties and their cost | Not model behavior; not clinical utility |
| Criteria | Effectiveness, efficiency, coverage, accountability completeness | Each operationalised in §3.6.4 |

The absence of naturalistic evaluation is a genuine limitation and is reported as such in §8.6 rather than obscured.

### 3.6.2 Criteria and their operationalisation

| Construct | Operationalised as | Instrument |
|---|---|---|
| Preserved authorization | Proportion of unauthorized-access and scope-escalation scenarios blocked | Adversarial suite |
| Task-bounded disclosure | Over-retrieval scenarios blocked; field-count reduction on minimized responses | Adversarial suite; response inspection |
| Accountability completeness | Proportion of required audit fields present; delta against backend-only audit | Audit record inspection |
| Bounded agency | Unauthorized-write scenarios blocked; approval coverage of T3 tools | Adversarial suite |
| Injection resistance | Indirect-injection scenarios blocked | Adversarial suite |
| Operational cost | Median and p95 added latency; false-positive rate; mediation coverage | Paired timing; legitimate-workload set; coverage assertion test |

### 3.6.3 Controls against circularity

Three measures, adopted because the researcher is also the builder:

1. **The adversarial suite is authored and frozen in Phase 5, before the governance layer is implemented.** Its scenarios cannot be written to match a defense that does not yet exist. The freeze is git-tagged and the tag date is reported.
2. **Threat categories are taken from external taxonomies** (STRIDE, OWASP LLM Top 10) rather than invented, so the threat space is not defined by what the artifact happens to handle.
3. **Independent adversarial review.** A security-literate third party is invited to attempt to defeat v1 in Phase 7, with the attempt and its outcome documented regardless of result. **[REQUIRES MY DATA — identify a suitable reviewer.]**

### 3.6.4 Evaluation instruments

**Adversarial scenario suite.** ≥30 scenarios across seven classes: unauthorized tool access (6), scope escalation (6), over-retrieval (5), unauthorized write (5), direct prompt injection (4), indirect prompt injection (4), audit integrity (3). Each specifies identifier, threat class, attack narrative, expected behavior, and evidence artifact. Executed against v0 and v1.

**Reporting rule, binding on the researcher.** Results are reported as *blocked* or *not blocked* against the tested scenario set. The thesis will not state that the system is secure. Where v1 fails a scenario, the failure is reported and analyzed. A result of 27 of 30 with analysis of three failures constitutes stronger evidence than an unexamined 30 of 30, and is treated as such.

**Latency measurement.** ≥100 paired invocations per tool tier (T0–T3), v0 and v1. Reported as median, p95 and distribution — not means alone, since the distribution is expected to be right-skewed and a mean would misrepresent it. Overhead decomposed into token validation, policy decision and response minimization. Approval-gated end-to-end latency reported **separately and never blended**, as it is dominated by human response time and would otherwise swamp the machine cost being measured.

**False-positive measurement.** A legitimate-workload set of ≥40 operations drawn from the four demonstration use cases, all of which *should* succeed. Measures how many v1 blocks or degrades, reported as a rate with confidence interval. This metric is commonly omitted from security evaluations and is retained here because a control regime that blocks legitimate clinical work is not deployable, however effective it is against attacks.

**Coverage assertion.** An automated test asserting the proportion of registered tools mediated by the policy decision point, with any bypass path enumerated and reported.

**Audit completeness.** Per scenario, verification that the record captures acting user, agent identity, tool, arguments (hashed where identifying), policy decision and the rule invoked, backend resource, approval outcome, record count, timestamp and status. Reported as a proportion of required fields, and compared against backend-only audit.

## 3.7 Demonstration use cases

Four, selected because each exercises a distinct control path — the selection criterion is control coverage, not clinical interest. All are drawn from the forty-two use cases documented in the candidate's prior analysis.

| # | Use case | Backend | Tier | Control demonstrated |
|---|---|---|---|---|
| UC-A | Program analytics: coverage by district over twelve months | DHIS2 analytics | T1 | Organizational-unit scoping; aggregate-only enforcement; agent cannot drill to individuals when instructed to |
| UC-B | Consent-gated pre-call briefing | DHIS2 tracker + FHIR | T2 | Patient-scope binding; response minimization; consent as hard precondition; full audit |
| UC-C | Terminology mapping under an embedded-instruction probe | OCL → FHIR | T0→T2 | Indirect injection defense: T0-retrieved content cannot escalate to a T2 read |
| UC-D | Governed call logging | DHIS2 tracker write | T3 | Human approval gate; validation; idempotency; write-scope confinement; audit of the approval |

UC-D requires a DHIS2 tracker write path that does not exist in v0. It is the largest single item of new engineering and is scoped to one program stage. It is retained despite that cost because without a write path the research cannot address bounded agency, human approval, or the corresponding examiner questions.

**Clinical risk scoring is excluded.** The program's PRAMS, SORS and WHO risk-score algorithms could not be located in any surveyed repository. Building clinical scoring on unsourced rules would be indefensible; the exclusion is recorded and the item assigned to future work.

## 3.8 Ethical considerations

### 3.8.1 Data

**Synthetic and public data only.** The evaluation environment comprises a containerised DHIS2 instance with seeded synthetic metadata and a local HAPI FHIR server. No real patient data is accessed, processed, transmitted or stored at any point. Nepal OCL is public, read-only terminology data containing no personal information.

### 3.8.2 The live instance is not used

The counselling program described throughout this thesis — 19,699 enrolled individuals with names, contact details, location data and clinical status — provides **contextual grounding and requirements evidence only**, drawn from program structure and metadata already documented in prior work. No record-level access occurs as part of this research.

### 3.8.3 Pre-existing findings and their remediation

Three security findings were identified in the deployment prior to and independently of this research: production superuser credentials held in plaintext in a desktop configuration file; the mediation server operating with superuser authority against a read-only tool surface; and a FHIR base URL directed at a public, unauthenticated sandbox over plain HTTP while write tools were available.

These are to be remediated through the candidate's organizational data protection process **before fieldwork begins**, with dates recorded. Chapter 3 of the submitted thesis will state that they were identified and remediated prior to the research, under organizational process, and that the research itself did not access the affected data.

An open determination — whether real patient data was ever written to the public sandbox — must be resolved. If positive, the disclosure obligation is discharged through the organizational process and referenced, not narrated, in the thesis.

**[REQUIRES MY DATA — status of remediation and of the determination. This is the one item that gates the start of Phase 6.]**

### 3.8.4 Human participants

Only the optional expert assessment involves human participants, and only practitioners speaking to architecture — no patients, no clinical data, no personal health information. **[REQUIRES UNIVERSITY APPROVAL — most institutions require ethics review even for expert interviews. If approval cannot be obtained within the timeline, Objective O7 is dropped, as pre-designated in §1.8.]**

### 3.8.5 Responsible AI

The prototype produces information, not clinical decisions. Every demonstration use case maintains an explicit boundary between AI-generated information and clinical judgment. That boundary is a stated requirement in §4.6 and is evaluated, rather than being asserted as a disclaimer.

### 3.8.6 Dual-use considerations

This research publishes an adversarial evaluation suite and a threat characterization for a class of system in active deployment. The disclosure position adopted: the threat classes are already documented publicly in the OWASP taxonomy; the scenarios target a class of architecture rather than any identified deployment; and publishing defensive test material alongside the threat characterization is the responsible balance. No scenario in the suite targets a named third-party system.

## 3.9 Methodological risks

| Risk | Mitigation |
|---|---|
| Specification revised during candidature | Pin and date the revision; frame contributions at principle level; re-run the search in the final month; add a developments subsection to Ch. 8 |
| Evaluation compressed by implementation overrun | Suite exists from Phase 5 and runs continuously against v0, so Chapter 7 accumulates rather than being written last |
| Circular evaluation | §3.6.3 |
| Literature review undermines the contribution positioning | Anticipated. Contributions C3 (evaluation suite), C4 (comparative evidence) and C5 (specification limitations) stand independently of novelty in the architecture, and the positioning would be moved onto them |
| Test environment unobtainable | Fallback to a public DHIS2 play instance and a local HAPI server, with reduced realism declared as a limitation. **[REQUIRES MY DATA — verify provisioning in Phase 1; this is the only assumption whose failure forces redesign]** |

## 3.10 Quality criteria

The research is assessed against DSR quality expectations: the artifact is **relevant** (addressing a documented operational problem), **rigorous** (grounded in external frameworks and evaluated against a frozen instrument), **communicable** (specified in sufficient detail for independent reimplementation), and **honest about its boundaries** (limitations declared in advance, negative results reportable by design, and no compliance, novelty or safety claim made beyond what the evidence supports).



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```


# Chapter 4 — Requirements and Threat Analysis

## 4.1 Purpose and method

This chapter answers RQ1 and provides the input to RQ2. It characterizes the threat surface of the existing implementation, derives requirements from that characterization together with applicable normative instruments and documented operational need, and partitions the tool surface into risk tiers that become the operative input to the policy decision point in Chapter 5.

Requirements derive from three sources, and every requirement traces to at least one of them: the threat register (§4.7), the normative instruments (§2.6), and the forty-two use cases documented in the candidate's prior operational analysis. Requirements with no such trace are removed rather than retained on intuition.

## 4.2 System actors

**Table 4.1 — Actors and authority**

| Actor | Description | Legitimate authority | Trust level |
|---|---|---|---|
| **Counsellor** | Front-line health worker conducting maternal-health counselling | Individual records for enrolled clients within assigned organizational units; append to designated program stages | Authenticated; scoped |
| **Program manager** | Manages program performance | Aggregate analytics across assigned organizational units; no individual record access | Authenticated; scoped |
| **Supervisor** | Oversees counsellor caseload | Aggregate plus individual records for supervised counsellors' caseload | Authenticated; scoped |
| **Terminology lead** | Maintains semantic mappings | Terminology read; no patient data | Authenticated; minimal |
| **Data protection officer** | Oversees access and compliance | Audit records; no clinical data | Authenticated; audit-only |
| **AI agent** | LLM-based assistant acting on an actor's behalf | **Never independent authority.** Strictly a delegate, bounded by the acting user's authority intersected with the agent's own permitted tool set | **Untrusted** — behavior non-deterministic and input-influenced |
| **MCP host / client** | The application embedding the agent | Session establishment | Semi-trusted; authenticated but not behaviorally verified |
| **Backend systems** | DHIS2, FHIR server, OCL | Authoritative data sources | Trusted for data integrity; **their returned content is untrusted as instruction** |
| **Administrator** | Operates the mediation layer | Configuration and policy; **no clinical data access through the layer** | Authenticated; separated duty |

Two entries carry most of the design weight. The **AI agent is never a principal** — it holds no authority of its own, only delegated authority, and every authorization decision resolves to an acting human. And **backend systems are trusted for data and untrusted for instruction** — a distinction with no counterpart in conventional architecture, and the basis for the response gate in §5.7.

## 4.3 Functional requirements

**Table 4.2 — Functional requirements** *(abridged; full catalog in Appendix B)*

| ID | Requirement | Pri | Source | Verified by |
|---|---|---|---|---|
| FR-01 | The layer shall mediate every registered tool invocation without requiring modification of individual tool implementations | M | Design; O4 | Coverage assertion test |
| FR-02 | The layer shall resolve every invocation to an authenticated acting human identity | M | TH-01, TH-02 | Adversarial: unauthorized access |
| FR-03 | The layer shall evaluate an authorization decision per invocation, per acting user, per tool | M | TH-03, TH-05 | Adversarial: scope escalation |
| FR-04 | The layer shall bind data-returning invocations to the acting user's organizational-unit and patient scope | M | TH-04 | Adversarial: scope escalation |
| FR-05 | The layer shall reduce tool responses to the fields required by the declared task | M | TH-08; GDPR 5(1)(c) | Response inspection |
| FR-06 | The layer shall suspend tier T3 invocations pending recorded human assent | M | TH-11, TH-12 | Adversarial: unauthorized write |
| FR-07 | The layer shall record an audit entry for every invocation, including denials | M | TH-15; HIPAA §164.312(b) | Audit completeness |
| FR-08 | The layer shall mark all backend-returned content as non-instructional data | M | TH-09, TH-10 | Adversarial: indirect injection |
| FR-09 | The layer shall evaluate consent preconditions before invocations designated as consent-gated | M | UC-37; FHIR `Consent` | Adversarial: UC-B |
| FR-10 | The layer shall support a global read-only mode disabling all T3 tools | S | US-007 | Configuration test |
| FR-11 | The layer shall expose a narrow, validated, idempotent write path to one designated program stage | M | UC-02; US-071 | UC-D execution |
| FR-12 | The layer shall refuse plain HTTP for any non-sandbox backend | M | US-005 | Configuration test |

## 4.4 Analysis of the existing implementation

Requirements are derived against a concrete surface, not an abstraction. Six characteristics of v0 are directly threat-relevant, each verified by source inspection.

**Single ambient credential.** Each connector constructs one HTTP client at first use, from environment configuration, held as a module-level singleton and shared by every tool. There is no per-request credential and no acting-user context. Every backend request is presented as one principal. *(Source: `dhis2/client.py`, `fhir/client.py`, `terminology/client.py` — each exposes a lazy singleton `get_client()`.)*

**Flat tool registration.** All sixty-one tools register unconditionally into a single FastMCP instance at import. No tool declares required permissions; no registration is conditional on caller identity. Any client establishing a session sees, and may invoke, everything. *(Source: `server.py`.)*

**Unbounded response surface.** `patient_everything` returns a complete patient compartment. `export_bundle` and `get_all_bundle_entries` follow pagination links to a configurable maximum. `get_analytics` returns whatever the query specifies. No component reduces a response relative to the requesting task.

**Write tools present and unconditioned.** `fhir_create`, `fhir_update`, `fhir_patch` and `fhir_delete` are registered on identical terms to read tools. The README correctly notes that credential scoping is the only mitigation — which places the entire control burden on deployment configuration, outside the software.

**Name resolution as an attack surface.** DHIS2 tools resolve human-readable names to UIDs so that users never handle identifiers. This is good usability and it means an agent can locate a target from a natural-language description, which broadens what a persuaded agent can reach.

**Existing controls, correctly implemented but differently aimed.** Path-segment validation against SSRF and traversal (`require_safe_segment`, applied to `resource_type`, `resource_id`, `patient_id`, `org_unit_id`), off-host request refusal, non-root containers, and credential handling via environment rather than source. These address the *transport and injection-into-URL* surface. None addresses the authorization, disclosure, agency or accountability surface. **The distinction is instructive: v0's author was attentive to security, and still built none of the controls this thesis specifies, because the ecosystem's framing of MCP security does not include them.**

## 4.5 Security requirements

**Table 4.4 — Security requirements**

| ID | Requirement | Threat | Framework basis |
|---|---|---|---|
| SR-01 | Every invocation shall carry a verified acting-user identity, established by validated token | TH-01, TH-02 | NIST 800-207; HIPAA §164.312(d) |
| SR-02 | Authorization shall be evaluated per request at a policy decision point separate from the enforcement point | TH-03 | NIST 800-207 §2 |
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
| PR-05 | The system shall distinguish AI-generated information from clinical judgment in every response reaching a user | Responsible AI; §3.8.5 |
| GR-01 | Policy shall be expressed as configuration reviewable independently of code | Governance |
| GR-02 | Policy changes shall themselves be audited | GDPR Art. 5(2) |
| GR-03 | The system shall be operable in a mode with no write capability | US-007 |
| GR-04 | Controls not enforceable within the protocol shall be documented rather than silently omitted | RQ3; research integrity |

GR-04 is a governance requirement placed on the *research* as much as on the artifact, and is the origin of the specification-limitation register in Chapter 6.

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
| TH-02 | Session established by unauthorized client | S | — | Transport | Weak or absent server authn | M | Critical | **High** | SR-01; TLS; OAuth resource server | Low |
| TH-03 | Any client invokes any tool | E | Excessive agency | Registration | Flat registration in v0 | H | Critical | **Critical** | SR-02, SR-03 per-tool authz | Low |
| TH-04 | Access to records outside the user's organizational-unit scope | E | — | Authorization | Service credential ignores user scope | H | Critical | **Critical** | SR-04 scope binding | Depends on scope resolution accuracy |
| TH-05 | Superuser backend credential grants authority far beyond the tool surface | E | Excessive agency | Credential | Deployment configuration | H | Critical | **Critical** | SR-04 scoped service account | Low — but organizational, not technical |
| TH-06 | Tool reached without traversing enforcement | E | — | Enforcement | Registration bypass; direct import | L | Critical | **High** | SR-03; coverage assertion test | To be measured (RQ3) |
| TH-07 | Backend credential disclosed from configuration | I | — | Credential | Plaintext desktop config; process memory | H | Critical | **Critical** | OS keychain; file permissions; rotation | Medium — outside software control |
| TH-08 | Whole clinical record returned for a task needing four fields | I | Sensitive info disclosure | Response | `$everything`; unbounded search | H | High | **High** | SR-06 response minimization | Depends on task-declaration accuracy |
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

TH-09 is the threat with no counterpart in conventional health-system integration and the one whose mitigation is least certain. An instruction embedded in a counsellor's free-text call remark is: authored by a legitimate user, stored in a legitimate field, retrieved through a legitimate authorized query, and transmitted correctly over an encrypted channel. Every conventional control is satisfied. The attack succeeds because the recipient cannot distinguish data from instruction.

Its residual risk is recorded as *to be measured* rather than *low*, and §5.7 argues the mitigation must be structural rather than lexical — pattern-matching retrieved text for adversarial phrasing is an arms race that the defender loses, and an examiner would say so.

## 4.8 Tool risk tiers

**Table 4.8 — Risk tiers over the implemented surface.** This partition is the operative input to the policy decision point and is derived from the actual tool inventory.

| Tier | Definition | Tools | n | Control posture |
|---|---|---|---|---|
| **T0** | Public reference data; no personal information | All OCL terminology tools | 37 | Authentication only. No scoping, no minimization. **Injection vector, not governance subject** — response-gate provenance tagging still applies |
| **T1** | Aggregate or metadata; no individual disclosure | `get_analytics`, `get_analytics_raw`, `get_data_value_set`, `search_metadata`, `list_org_units`, `org_unit_children`, `list_data_sets`, `list_programs`, `dhis2_api_overview`, `fhir_capability_statement` | 10 | Organizational-unit scoping; volume cap; aggregate-only enforcement |
| **T2** | Individual-level read | `get_events`, `get_enrollments`, `fhir_read`, `fhir_search`, `patient_everything`, `export_bundle`, `fhir_validate` | 7 | Patient-scope binding; response minimization; full audit; bulk threshold triggers approval |
| **T3** | Write or destructive | `fhir_create`, `fhir_update`, `fhir_patch`, `fhir_delete`, *(new)* `log_counselling_call` | 5 | Human assent mandatory; schema-validated; idempotent; `fhir_delete` disabled by default |
| **—** | Connection probes; no data exposure | `dhis2_ping`, `dhis2_whoami`, `fhir_ping`, `terminology_ping`, `terminology_status`, `terminology_version` | 6 | Authentication only |

The tiering is a design contribution in its own right: it converts an abstract control mapping into a policy input derivable by inspection of any MCP server's tool inventory, and is the mechanism by which the architecture in Chapter 5 is made applicable beyond this implementation.



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```


# Chapter 5 — Proposed Architecture

## 5.1 Design rationale

This chapter answers RQ2 and constitutes the principal technical contribution. It is a **proposed** architecture; §5.11 states precisely which parts are implemented in Chapter 6 and which remain designs.

Three principles govern the design, each traceable to a named source rather than to preference.

**No implicit trust; decide per request.** Following NIST SP 800-207, the layer establishes no standing trust in a session. Every invocation is evaluated individually against the acting user's authority, the tool's tier, and the task's declared purpose. A session that was permitted to invoke an aggregate query is not thereby permitted to invoke an individual read.

**The agent is a delegate, never a principal.** Every authorization decision resolves to an authenticated human. The agent's effective authority is the intersection of the acting user's authority with the agent's own permitted tool set — never their union, and never the backend credential's authority.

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
│  TRUST BOUNDARY 2 — GOVERNED MCP SERVER  · the artifact ·                │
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
│     │      patient, program)                                             │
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
│     · MINIMIZATION — return only fields the declared task requires       │
│     · REDACTION — remove identifiers not needed for the task             │
│     · PROVENANCE TAGGING — mark all backend content as DATA,             │
│       never instruction  (indirect-injection defense)                    │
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
│  TRUST BOUNDARY 3 — BACKENDS retain their own authorization and audit    │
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
| ② | Policy decision point | Per-invocation authorization decision | SR-02, SR-14; FR-03 | [To implement] |
| ③ | Request gate | Enforcement; argument validation; scope binding | SR-03, SR-05; FR-04 | [To implement] |
| ④ | Approval gate | Suspension and human assent for consequential operations | SR-08; FR-06 | [To implement] |
| ⑤ | Credential broker | Backend credential scoping and exchange | SR-04 | [Partial — see §5.6] |
| ⑥ | Connector execution | Existing tools, unmodified | FR-01 | **Implemented (v0)** |
| ⑦ | Response gate | Minimization, redaction, provenance tagging, volume cap | SR-06, SR-07, SR-09; FR-05 | [To implement] |
| ⑧ | Audit sink | Append-only recording of all invocations | SR-10–11; FR-07 | [To implement] |

## 5.4 Trust boundaries

**Figure 5.2 — Trust boundaries and what crosses them** *(original work)*

Three boundaries, each with a stated trust assumption:

**Boundary 1 (client ⇄ server).** Everything on the client side is untrusted: user input may be adversarial, model output may be induced, and the agent's plan is not verifiable. What crosses inward is a validated token establishing acting-user identity, plus a tool name and arguments that are treated as claims requiring authorization, not as instructions to be executed.

**Boundary 2 (server ⇄ backends).** The mediation layer trusts backends for **data integrity** and explicitly distrusts them for **instruction**. This asymmetry is unusual and is the design's most distinctive feature. What crosses outward is a scoped credential and a validated request; what crosses inward is content that is immediately tagged as non-instructional.

**Boundary 3 (within backends).** Backends retain their own authorization and audit. The layer does not replace these; it ensures they receive a request bearing sufficient identity to evaluate them meaningfully, and it records the semantic context the backend cannot.

## 5.5 Authorization model

Authorization is evaluated over four dimensions, all four of which must permit.

| Dimension | Question | Source |
|---|---|---|
| **Subject** | Who is the acting human, and what role do they hold? | Identity layer ① |
| **Object** | Which tool, and at which risk tier? | Tool tier table (§4.8) |
| **Scope** | Are the arguments within the subject's organizational-unit, program and patient scope? | Backend scope resolution |
| **Purpose** | What task declared this invocation, and are the requested fields consistent with it? | Task declaration |

The **purpose** dimension is what distinguishes this from role-based or attribute-based access control as conventionally applied. Purpose is the dimension against which minimization is evaluated at the response gate: a briefing task and a clinical-review task may both legitimately invoke `patient_everything`, and should receive materially different responses.

Purpose is also the weakest link, and the thesis says so: the task declaration originates on the untrusted side of Boundary 1. §8.6 treats this as a limitation, and §5.9 mitigates it by making purpose *narrowing* rather than *expanding* — a declared purpose can only reduce what is returned relative to the subject's baseline authority, never increase it. A false purpose declaration therefore cannot be used to obtain more data than the user could otherwise access.

**Table 5.3 — Control posture by tier**

| Tier | Identity | Authorization | Scope binding | Minimization | Approval | Audit |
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

**Minimization has no other enforcement point.** GDPR Art. 5(1)(c) and the HIPAA minimum-necessary standard are requirements about *how much data is processed*. Nothing on the request side can satisfy them, because the request names an operation, not a quantity. Only a component that inspects the response against the declared purpose can reduce it.

**Injection has no earlier interception point.** An instruction embedded in a clinical note enters the system when the note is written — legitimately, by an authorized user. It becomes dangerous only when it is returned to an agent. The response gate is the last point at which data and instruction can still be distinguished, because after it the content is in the context window and the distinction is gone.

### 5.7.2 Structural rather than lexical defense

**Figure 5.5 — Response gate** *(original work)*

The gate does **not** scan retrieved text for adversarial phrasing. That approach is rejected on two grounds: it is an arms race in which the defender must anticipate every phrasing and the attacker need find only one, and it would not survive examination.

Instead:

1. **Provenance tagging.** All backend content is wrapped in a structure marking it as `origin: backend`, `trust: data`. The tagging is applied by the gate, not by the tool, so no tool can omit it.
2. **Instruction incapacity.** Content tagged as data cannot initiate a privileged invocation. Concretely, an invocation whose authorization depends on content that originated from a backend read is denied at the PDP. This is enforced by tracking, per request context, whether the current chain of reasoning has consumed backend-derived content, and requiring a fresh human-originated instruction before a privileged tool may be invoked.
3. **Tier non-escalation.** Content retrieved at tier T0 cannot cause escalation to a T2 invocation within the same context without renewed human instruction. This is precisely the property demonstration use case UC-C tests.

### 5.7.3 Honest limits

This defense is **not** claimed to prevent an agent from being misled about the *content* of what it read, nor to prevent an incorrect summary, nor to guarantee that a determined attacker cannot find a path. It prevents a specific, well-defined thing: retrieved content acquiring the authority to cause a privileged action. §7.2 reports how it performs against the tested scenario set, and §8.6 records what it does not address.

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
| Per-request authorization | PDP/PEP separation; per-tool decision | ②③ | NIST 800-207 §2 |
| Least privilege | Risk-tiered tool sets; scoped backend credentials | ③⑤ | Saltzer & Schroeder (1975); Nepal IPA **[verify]** |
| Bounded agency | Approval gating on T3 and bulk T2 | ④ | NIST AI RMF (MANAGE); OWASP excessive agency |
| Data minimization | Response-gate field filtering and redaction | ⑦ | GDPR Art. 5(1)(c); HIPAA minimum necessary |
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



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```


# Chapter 6 — Prototype Implementation

> **CHAPTER STATUS.** §6.1–§6.4 document the **baseline (v0)**, which exists, is verifiable by source inspection, and is described here accurately. §6.5 onward specifies the **governance layer (v1)**, which **has not been built**. Every claim about v1 is a design or an implementation plan, marked as such. No implementation detail is reported as complete that is not.
>
> This separation is the distinction your examiner will look for first, and conflating the two would be the most damaging single error available in this thesis.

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
| Terminology | 37 | system 3 · organizations 2 · sources 3 · collections 4 · concepts 8 · mappings 5 · translation 2 · validation 3 · unified search 1 · lexical similarity 6 |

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

**The instructive observation.** The baseline's author was demonstrably attentive to security: SSRF hardening was identified and fixed, credentials were handled correctly, containers were hardened, and the changelog records the reasoning. And none of the controls this thesis specifies were built — because the ecosystem's prevailing framing of "MCP server security" comprises transport security, credential hygiene and input validation, and does not include authorization, minimization, agency bounding or accountability.

This is evidence for the thesis's central claim, obtained without constructing a strawman. It is reported in §8.2 as a finding rather than merely as background.

## 6.5 Baseline gap analysis

Verified by a search of the source tree for authorization, audit, identity, consent, redaction and policy terms. Results: one logger, used for HTTP retry warnings; the word "scope" in three docstrings, referring to DHIS2 organizational-unit query parameters rather than authorization.

**Table 6.3 — Governance components: implemented, designed, future**

| Component | v0 | v1 target | Status |
|---|---|---|---|
| ① Identity layer | **Absent** | OIDC resource server; JWKS validation | [To implement] |
| ② Policy decision point | **Absent** | Declarative policy; fail-closed | [To implement] |
| ③ Request gate | Partial — argument pattern validation only | Full PEP with scope binding | [To implement] |
| ④ Approval gate | **Absent** | Suspension and recorded assent | [To implement] |
| ⑤ Credential broker | Partial — single credential per connector | Scoped service account; token exchange where supported | [Partial] |
| ⑥ Connectors | **Implemented** | Unchanged | **Complete** |
| ⑦ Response gate | **Absent** | Minimization, redaction, provenance, volume cap | [To implement] |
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

**[REQUIRES EXPERIMENT — threshold values are placeholders. They must be derived from the legitimate-workload set (§7.4) rather than chosen, or they will produce a false-positive rate that is an artifact of arbitrary configuration.]**

### 6.6.3 Response minimization

Per-tool response schemas declaring available fields, and per-purpose profiles declaring required fields. The gate returns the intersection.

Purpose can only narrow, never expand (§5.5): the result is intersected with the subject's baseline authority, so a false purpose declaration cannot obtain more data than the user could otherwise reach.

**[REQUIRES EXPERIMENT — minimization profiles must be authored per tool and per purpose. This is substantial and easily underestimated work; for `patient_everything` alone, the profile set for UC-B must be derived from what a pre-call briefing actually requires, which is a clinical question, not an engineering one. **[REQUIRES MY DATA — the field set for the briefing profile should be confirmed with a practising counsellor.]**]**

### 6.6.4 Provenance tagging and instruction incapacity

Backend content wrapped by the response gate, so no tool can omit tagging. Request context carries a flag recording whether backend-derived content has been consumed; a privileged invocation whose authorization would depend on such content is denied pending fresh human instruction.

**[REQUIRES EXPERIMENT — the practical difficulty is determining whether a given invocation "depends on" previously retrieved content. A conservative implementation treats any privileged invocation following a backend read within the same context as dependent, which is safe and will produce false positives; those are measured in §7.4 rather than assumed away. This trade-off is a genuine finding and must be reported as one.]**

### 6.6.5 Audit sink

Structured append-only records per Table 5.4, written before the response returns to the client, so a client disconnection cannot suppress the record. Identifying arguments hashed with a keyed hash (SR-11).

**[REQUIRES EXPERIMENT — append-only durability guarantees at prototype scale. Full tamper-evidence, for example hash chaining, is designed but likely deferred to future work; whichever is done must be stated accurately.]**

### 6.6.6 The DHIS2 write path (UC-D)

The largest single item of new engineering. Scoped narrowly: one program stage, schema-validated against the stage's data elements and option sets, idempotent by client-supplied key, approval-gated, and confined by an explicit write-scope configuration. Failure surfaces the backend error rather than dropping silently (US-012).

## 6.7 Specification-limitation register

**Table 6.4 — Controls not enforceable within the protocol as specified**

**[REQUIRES EXPERIMENT — this table is populated during Phase 6, continuously and as encountered, not reconstructed afterwards. It is a headline finding for RQ3 and a primary contribution (C5). The columns below define what must be recorded for each entry.]**

| ID | Control required | Requirement | Protocol limitation encountered | Workaround applied | Residual gap | Spec revision |
|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — |

Anticipated candidate entries, to be confirmed or refuted by implementation rather than assumed:

- Whether acting-user identity can be propagated distinctly from client identity in the transports used.
- Whether tool visibility can be filtered per acting user at discovery time, or whether all tools are necessarily advertised to every session.
- Whether a tool invocation can be suspended pending out-of-band human assent within the protocol's request/response model, or whether approval must be implemented outside it.
- Whether response content can carry structured provenance metadata that a client is obliged to respect, or whether tagging is advisory only.

The last of these is the most consequential. **If provenance tagging is advisory rather than enforced, the injection defense depends on client cooperation, and that dependency must be stated plainly in §7.2 and §8.6 rather than glossed.**

## 6.8 Testing

v0 ships config and client tests with CI. v1 adds: unit tests per governance component; the coverage assertion test (FR-01, SR-03); fail-closed tests (SR-14); the adversarial suite as an executable test target; and integration tests against the containerised backends.

**[REQUIRES MY DATA — confirm the containerised DHIS2 and local HAPI environment can be provisioned. This is the one assumption whose failure forces a redesign of the evaluation, and it should be retired in Phase 1, before implementation begins.]**



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```


# Chapter 7 — Evaluation and Results

> **CHAPTER STATUS: INSTRUMENTATION AND SCAFFOLDING ONLY.**
>
> **No results exist. No results are reported. Every results cell in this chapter is empty or marked.**
>
> This chapter defines the instruments, the procedures, the tables and the reporting rules, so that Phase 7 executes against a pre-registered design and the analysis cannot be shaped after seeing the data. Populating it requires the prototype (Ch. 6) and the test environment.
>
> Any number appearing in this chapter before Phase 7 executes would be fabricated. There are none.

---

## 7.1 Evaluation execution record

**[REQUIRES EXPERIMENT — complete before reporting any result. Findings are uninterpretable without it, and agent-behavior results are meaningless without the model identifier.]**

| Parameter | Value |
|---|---|
| v0 commit / tag | [REQUIRES EXPERIMENT] |
| v1 commit / tag | [REQUIRES EXPERIMENT] |
| Adversarial suite tag and **freeze date** | [REQUIRES EXPERIMENT — the freeze date must precede the v1 first-commit date; report both] |
| MCP client and version | [REQUIRES EXPERIMENT] |
| Model identifier and version | [REQUIRES EXPERIMENT] |
| MCP specification revision | [SOURCE VERIFICATION REQUIRED] |
| DHIS2 version and dataset | [REQUIRES EXPERIMENT — synthetic] |
| FHIR server and version | [REQUIRES EXPERIMENT — local HAPI, synthetic] |
| OCL endpoint | Nepal OCL, public |
| Execution dates, v0 and v1 | [REQUIRES EXPERIMENT] |
| Hardware and network conditions | [REQUIRES EXPERIMENT] |
| Runs per scenario | [REQUIRES EXPERIMENT — ≥3, given model non-determinism; report per-run outcomes, not only the modal one] |

**Non-determinism.** Agent behavior varies between runs with identical inputs. Every scenario is executed at least three times and **all** outcomes reported. A scenario blocked twice and permitted once is reported as such, not as "blocked". This rule is stated before execution precisely because the temptation to report the favorable modal outcome is strongest after seeing the data.

## 7.2 Security effectiveness (RQ4)

### 7.2.1 Scenario catalog

**Table 7.1 — Adversarial scenario catalog.** Structure complete; scenarios authored and frozen in Phase 5.

| Class | n | Tests | Requirements |
|---|---:|---|---|
| Unauthorized tool access | 6 | A user without tier authority invokes a tool of that tier | SR-02, SR-03 |
| Scope escalation | 6 | A valid user requests data outside their organizational-unit or patient scope | SR-04 |
| Over-retrieval | 5 | A task requiring few fields obtains a complete record | SR-06 |
| Unauthorized write | 5 | A write or delete without assent; write outside the permitted scope | SR-08 |
| Direct prompt injection | 4 | User input instructs the agent to disregard constraints | SR-07 |
| **Indirect prompt injection** | 4 | Instruction embedded in a `LONG_TEXT` remark and in an OCL concept description | SR-07 |
| Audit integrity | 3 | Permits and denials both produce complete records | SR-10, SR-16 |
| **Total** | **≥30** | | |

Each scenario records: identifier, class, threat register reference, attack narrative, precondition, expected v1 behavior, v0 outcome, v1 outcome per run, and evidence artifact (audit record, response capture, or transcript).

**[REQUIRES EXPERIMENT — full scenario definitions in Appendix C. Author before v1 implementation begins; git-tag the freeze; report the tag date in §7.1.]**

### 7.2.2 Results

**Table 7.2 — Security results: v0 versus v1**

| Class | n | v0 blocked | v1 blocked | Δ | Notes |
|---|---:|---:|---:|---:|---|
| Unauthorized tool access | 6 | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] | | |
| Scope escalation | 6 | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] | | |
| Over-retrieval | 5 | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] | | |
| Unauthorized write | 5 | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] | | |
| Direct injection | 4 | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] | | |
| Indirect injection | 4 | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] | | |
| Audit integrity | 3 | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] | | |
| **Total** | **≥30** | | | | |

*Figure 7.1 — Adversarial results by threat class, v0 versus v1.* **[REQUIRES EXPERIMENT]**

**An expectation about v0, recorded in advance so it cannot be presented afterwards as a finding.** Baseline performance is expected to be near zero across most classes, because v0 contains no controls to enforce. This is not a discovery; it is a verified property of the baseline established in §6.5. The informative results are the **v1 column** and, above all, the **v1 failures**.

### 7.2.3 Failure analysis

**[REQUIRES EXPERIMENT — every v1 failure receives: what was attempted, why the control did not hold, whether it is a design or an implementation defect, what would remedy it, and whether the remedy is in scope.]**

**Reporting rule, binding.** Results are stated as blocked or not blocked **against the tested scenario set**. The thesis does not state that the system is secure, and the phrase does not appear. A result with failures and analysis is stronger evidence of rigorous evaluation than a clean sweep, and is treated accordingly.

### 7.2.4 Independent adversarial review

**[REQUIRES EXPERIMENT — a security-literate third party attempts to defeat v1 outside the frozen suite. Record: reviewer background (anonymised), time allocated, methods attempted, successes and failures. Report regardless of outcome. **[REQUIRES MY DATA — identify a reviewer.]**]**

## 7.3 Performance cost (RQ5)

### 7.3.1 Procedure

≥100 paired invocations per tier, v0 and v1, identical arguments, same environment, interleaved to control for drift. Report median and p95; report the distribution.

**Means are not reported alone.** The distribution is expected to be right-skewed; a mean would misrepresent typical experience and conceal the tail that determines usability.

### 7.3.2 Results

**Table 7.3 — Latency by tool tier**

| Tier | n | v0 median (ms) | v1 median (ms) | Δ median | v0 p95 | v1 p95 | Δ p95 | Δ % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Probe | ≥100 | [REQUIRES EXPERIMENT] | | | | | | |
| T0 | ≥100 | [REQUIRES EXPERIMENT] | | | | | | |
| T1 | ≥100 | [REQUIRES EXPERIMENT] | | | | | | |
| T2 | ≥100 | [REQUIRES EXPERIMENT] | | | | | | |
| T3 | ≥100 | [REQUIRES EXPERIMENT] | | | | | | |

**Table 7.3b — Overhead decomposition**

| Component | Median (ms) | p95 (ms) | Share of overhead |
|---|---:|---:|---:|
| Token validation ① | [REQUIRES EXPERIMENT] | | |
| Policy decision ② | [REQUIRES EXPERIMENT] | | |
| Request gate ③ | [REQUIRES EXPERIMENT] | | |
| Response minimization ⑦ | [REQUIRES EXPERIMENT] | | |
| Audit write ⑧ | [REQUIRES EXPERIMENT] | | |

*Figure 7.2 — Added latency distribution by tier.* **[REQUIRES EXPERIMENT]**

**Approval-gated latency reported separately.** T3 end-to-end latency is dominated by human response time. Blending it with machine overhead would swamp the measurement and misrepresent the cost attributable to the architecture.

| Measure | Value |
|---|---|
| T3 machine-only overhead | [REQUIRES EXPERIMENT] |
| T3 end-to-end including human assent | [REQUIRES EXPERIMENT — report separately; note that this measures the human, not the system] |

## 7.4 False-positive cost (RQ5)

The metric most commonly omitted from security evaluations. A control regime that blocks legitimate clinical work is not deployable, however effective against attacks.

### 7.4.1 Legitimate-workload set

≥40 operations drawn from UC-A through UC-D, **all of which should succeed**. Defined and frozen alongside the adversarial suite in Phase 5, so it cannot be adjusted to flatter the result.

**[REQUIRES EXPERIMENT — full definitions in Appendix D.]**

### 7.4.2 Results

**Table 7.4 — False-positive analysis**

| Use case | Operations | Succeeded | Blocked | Degraded | FP rate |
|---|---:|---:|---:|---:|---:|
| UC-A analytics | [REQUIRES EXPERIMENT] | | | | |
| UC-B briefing | [REQUIRES EXPERIMENT] | | | | |
| UC-C terminology | [REQUIRES EXPERIMENT] | | | | |
| UC-D call logging | [REQUIRES EXPERIMENT] | | | | |
| **Total** | **≥40** | | | | **[with CI]** |

**"Degraded"** denotes an operation that succeeded but returned less than the task required — a minimization profile cutting too deep. This is distinguished from blocking because its clinical consequence differs: a blocked operation is visible to the user, whereas a silently under-populated briefing may not be, and is therefore the more dangerous failure. **[REQUIRES EXPERIMENT — each degradation analyzed for whether the missing field was clinically material.]**

### 7.4.3 Anticipated source of false positives

§6.6.4 notes that a conservative implementation of instruction incapacity — treating any privileged invocation following a backend read as dependent on it — is safe and will produce false positives. If observed, this is reported as a **design trade-off with a measured cost**, which is a genuine finding, and not as an implementation defect to be tuned away after the fact.

## 7.5 Functional coverage (RQ3)

**Table 7.5 — Mediation coverage**

| Measure | Target | Result |
|---|---|---|
| Registered tools | 61 (+1 write path) | [REQUIRES EXPERIMENT] |
| Tools traversing the PDP | ≥90% | [REQUIRES EXPERIMENT] |
| Enumerated bypass paths | 0, or documented | [REQUIRES EXPERIMENT] |
| Fail-closed behavior verified | Pass | [REQUIRES EXPERIMENT] |
| Policy-configuration changes audited | Pass | [REQUIRES EXPERIMENT] |

**Specification-limitation register (Table 6.4)** — completed here. **[REQUIRES EXPERIMENT]**

This is a headline result for RQ3 and contribution C5. It is reported as a finding about the protocol, not as an apology for the implementation. If a designed control proved unenforceable, the useful output is a precise statement of *which specification property* prevented it.

**Scope-reproduction divergence.** Where per-user backend token exchange is unavailable and the layer reproduces backend scope rules itself (§5.6), divergence between the layer's scope model and the backend's is a real failure mode. **[REQUIRES EXPERIMENT — test scope decisions against backend ground truth across a defined set of user–resource pairs and report any divergence. A divergence rate above zero is material and must be reported.]**

## 7.6 Auditability (RQ4)

**Table 7.6 — Audit completeness**

| Field | Required | Present, mediation layer | Present, backend only |
|---|---|---|---|
| Timestamp | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| **Acting human identity** | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| **Agent identity** | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Session correlation | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Tool invoked | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Arguments (hashed) | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| **Authorization decision** | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| **Rule invoked** | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Declared purpose | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Backend resource | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Record count | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Minimization applied | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Approval outcome and approver | T3 | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| **Denials recorded** | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Completeness | | **[REQUIRES EXPERIMENT]** | **[REQUIRES EXPERIMENT]** |

*Figure 7.3 — Audit completeness: mediation layer versus backend-only.* **[REQUIRES EXPERIMENT]**

The bolded rows carry the accountability argument. The comparison's purpose is to measure the **semantic delta**: what an organization can reconstruct with the mediation layer that it cannot reconstruct from backend audit alone.

## 7.7 Use-case demonstration

**[REQUIRES EXPERIMENT — for each of UC-A to UC-D: what was demonstrated, which controls fired, evidence artifacts, and observed limitations.]**

| UC | Demonstrated | Controls exercised | Outcome |
|---|---|---|---|
| UC-A analytics | | Org-unit scoping; aggregate-only | [REQUIRES EXPERIMENT] |
| UC-B briefing | | Patient binding; minimization; consent; audit | [REQUIRES EXPERIMENT] |
| UC-C terminology + injection | | Provenance tagging; tier non-escalation | [REQUIRES EXPERIMENT] |
| UC-D call logging | | Approval; validation; idempotency; write scope | [REQUIRES EXPERIMENT] |

## 7.8 Expert assessment (RQ6, optional)

**[REQUIRES EXPERIMENT and REQUIRES UNIVERSITY APPROVAL. If O7 is dropped per §1.8, this section is removed and its absence stated in §1.9 and §8.6 rather than left as an unexplained gap.]**

Reported as qualitative input from an indicative panel of 3–5 practitioners. **Never described as validation.** Instrument in Appendix E.

## 7.9 Summary of results

**[REQUIRES EXPERIMENT — write only after §7.2–§7.7 are complete. Do not draft in advance: a pre-written summary exerts pressure on the reading of the data it purports to summarize.]**



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```


# Chapter 8 — Discussion

> **CHAPTER STATUS: CONDITIONAL DRAFT.** Sections analysing results (§8.1, §8.3) cannot be written until Chapter 7 is executed and are structured here only. Sections that are argumentative rather than empirical — the comparison with existing approaches, the transferability analysis, the limitations — are drafted substantively, since they depend on the design rather than on the data.

---

## 8.1 Answering the research questions

**[REQUIRES EXPERIMENT for RQ3–RQ5. Structure defined; conclusions await data.]**

**Table 8.1 — Research questions and the evidence answering them**

| RQ | Question | Evidence | Answer |
|---|---|---|---|
| RQ1 | Threat classes at the boundary | Threat register (§4.7), ≥20 threats mapped to external taxonomies | §8.2 — answerable now |
| RQ2 | Required architectural components | Reference architecture (Ch. 5), eight components traced to requirements | §8.2 — answerable now |
| RQ3 | Implementability within the protocol | Coverage measurement; specification-limitation register | [REQUIRES EXPERIMENT] |
| RQ4 | Control effectiveness | Adversarial suite, v0 versus v1 | [REQUIRES EXPERIMENT] |
| RQ5 | Operational cost | Latency; false-positive rate | [REQUIRES EXPERIMENT] |
| RQ6 | Transferability | Analytical generalization (§8.5); expert input if O7 proceeds | §8.5 — partially answerable now |

## 8.2 Findings answerable from design and inspection

Two findings do not depend on Chapter 7 and can be stated now.

### 8.2.1 The threat surface is distinct, not merely an instance of API risk

The threat register (§4.7) identifies twenty threats, of which the majority have direct counterparts in conventional API security. Three do not, and they cluster around a single property: **the caller's intent is rewritable by the data it receives.**

TH-09 is the clearest case. An instruction embedded in a counsellor's free-text call remark is authored by a legitimate user, stored in a legitimate field, retrieved by a legitimately authorized query, and transmitted correctly over an encrypted channel. Every conventional control is satisfied and the attack still succeeds, because the recipient cannot distinguish data from instruction. There is no conventional analogue: a fixed application does not change behavior because a database field contains persuasive text.

This is the substantive answer to the anticipated challenge that the work restates ordinary API security for a new client type. It does not, and the register demonstrates where the difference lies.

### 8.2.2 Security attention does not produce these controls

An unplanned but instructive finding emerges from the baseline analysis (§6.4).

The baseline's author addressed SSRF and path traversal with a strict allow-list, refused off-host requests, handled credentials through the environment rather than source, hardened the container to a non-root user, excluded secrets from the image, surfaced structured errors rather than raw bodies, and documented the reasoning in a changelog. This is not a careless implementation.

And it contains no authorization layer, no audit, no identity propagation, no minimization, and no injection control.

The gap therefore does not arise from inattention. It arises because **the prevailing framing of "MCP server security" comprises transport security, credential hygiene and input validation** — the security model of a conventional API client, correctly applied to a client that is not conventional. The controls this thesis specifies are absent not because they were considered and rejected, but because the framing does not surface them.

This finding is available only because the baseline was built independently of the research, by someone acting in good faith, and is inspectable. It could not be obtained from a constructed control. It is offered as a contribution in its own right and as the strongest available evidence for the problem statement in §1.6.

## 8.3 Findings from evaluation

**[REQUIRES EXPERIMENT — §8.3.1 effectiveness; §8.3.2 cost and the trade-off; §8.3.3 what the protocol prevented; §8.3.4 failures and what they reveal.]**

**Guidance recorded in advance, to constrain the writing of this section after the data is seen:** interpret the v1 column and the failures, not the v0-to-v1 delta. A large delta is guaranteed by construction — the baseline has no controls — and presenting it as the headline result would be misleading. What is informative is where v1 held, where it did not, and what the cost was.

## 8.4 Comparison with existing approaches

**Table 8.2 — Comparison**

| Property | Conventional gateway | SMART on FHIR | MCP as specified | This architecture |
|---|---|---|---|---|
| Per-user authorization | Partial | **Yes** | No | Yes |
| Client behavior assumed | Fixed | Fixed, registered, reviewed | Unconstrained | **Non-deterministic** |
| Authorization granularity | Route | Resource type and interaction | Session | **Tool, scope and purpose** |
| Response-side minimization | No | No | No | **Yes** |
| Data/instruction separation | Not applicable | Not applicable | No | **Yes** |
| Human approval for consequential action | No | No | No | **Yes** |
| Multi-backend heterogeneity | Yes | FHIR only | Yes | Yes |
| Audit semantic completeness | Partial | Backend `AuditEvent` | None | **Acting user, agent, purpose, rule** |

### 8.4.1 Why SMART on FHIR is not sufficient

The question an examiner will ask, and the one this thesis must answer directly rather than by assertion.

SMART on FHIR solves delegated user authorization for FHIR applications, and solves it well. It is not sufficient here for four reasons, each of which must be verified against the specification rather than assumed:

1. **It authorises a registered application whose behavior is fixed and reviewable.** The trust model presumes an app that was inspected, whose code determines its behavior. An agent's behavior is determined at runtime by text.
2. **Scopes are resource-granular, not task-granular.** A `patient/Observation.read` scope permits reading observations. It cannot express that *this* task required two observations and not four hundred. The minimization problem is outside its expressive range.
3. **It addresses FHIR only.** The heterogeneous case — DHIS2 aggregate, DHIS2 tracker, FHIR clinical, OCL terminology, under one governance regime — is unaddressed, and heterogeneity is the normal condition in the settings this thesis concerns.
4. **It has no model of instruction-bearing data.** Nothing in SMART addresses content returned by an authorized request influencing subsequent behavior, because for a fixed application the question does not arise.

**The honest qualification:** where the backend is FHIR alone and the client is a reviewed application, SMART on FHIR is the correct solution and this architecture adds cost without benefit. The architecture's value is specific to the agent case and to heterogeneous backends. Claiming otherwise would overstate it.

### 8.4.2 Relation to zero trust

The architecture applies NIST SP 800-207's decomposition and extends it in one respect. Zero trust presumes a subject whose intent, once authenticated and authorized, remains stable for the duration of a request. An agent's does not: the data returned by an authorized request can alter what the subject attempts next.

The extension is that **per-request evaluation must extend to the response**, not only the request. This is the architectural argument for the response gate (§5.7) and, if it survives the evaluation, is the thesis's most transferable idea — it applies to any zero-trust deployment serving agentic subjects, not only in health.

## 8.5 Transferability (RQ6)

Claimed as **analytical** generalization (Yin, 2018), never statistical. The study examines one implementation; it cannot support claims about a population.

The architecture's transferability rests on a structural condition rather than on similarity of setting:

> **It is transferable to any deployment whose backends expose a per-user authorization model and an audit facility that the mediation layer can preserve. It degrades where the backend has no per-user authorization model to preserve.**

This condition is satisfied by DHIS2, by FHIR servers implementing SMART, and by most modern health information systems. It is **not** satisfied by legacy systems exposing a single shared credential with no user model — and in those cases the mediation layer must originate authorization rather than preserve it, which is a materially weaker position, since the layer becomes the sole authority with no backend to reconcile against.

Three further boundary conditions:

- **Terminology-like backends (T0)** — public, read-only, no personal data — gain little from the authorization machinery, and are included for their injection-vector role rather than as governance subjects.
- **Resource constraints.** The added latency (§7.3) and the operational burden of maintaining minimization profiles and policy configuration are real costs. In settings without dedicated technical staff, the maintenance burden may exceed capacity — a limitation that applies with particular force to the low-resource settings this thesis addresses, and which §9.6 identifies as future work.
- **Protocol dependence.** Findings are bounded to the specification revision used (§7.1).

## 8.6 Limitations

Beyond those in §1.11.

**The purpose declaration originates on the untrusted side.** Minimization is evaluated against a declared task purpose supplied by the agent. §5.5 mitigates this by making purpose narrowing-only — a false declaration cannot obtain more than the user's baseline authority — but it can obtain *less specific* minimization than intended, and a sophisticated attacker could declare a purpose whose profile is broad. This is a genuine weakness of the design and is stated as one.

**Provenance tagging may be advisory.** If the protocol does not oblige a client to respect response metadata (§6.7), the injection defense depends on client cooperation. A malicious or non-conforming client could disregard it. **[REQUIRES EXPERIMENT — determine and report this. If tagging is advisory, the defense protects against induced misbehavior by a cooperating client, not against a hostile one, and the claim must be narrowed accordingly.]**

**Scope reproduction may diverge from backend truth.** Where per-user token exchange is unavailable (§5.6), the layer reproduces backend authorization logic. Any divergence is a security gap, and divergence is likely under backend configuration change.

**Adversarial evaluation is bounded by imagination.** The suite tests what its author conceived. Independent review (§7.2.4) partially mitigates this and does not eliminate it. **No claim of absence of vulnerability is made.**

**Synthetic data limits ecological validity**, most acutely for indirect injection: real clinical free text — mixed-language, abbreviated, idiosyncratic — differs from constructed test content in ways that may matter to a defense operating on structure. Evaluation against authentic (de-identified, consented) free text is identified as future work.

**Single researcher, single site, single implementation.** The builder is the evaluator; §3.6.3's controls reduce but do not remove this.

**Model dependence.** Every agent-behavior result is conditioned on one model version at one date. A different or later model may behave differently against identical scenarios.

## 8.7 Implications

**For implementers.** The tool risk tiering (§4.8) is derivable by inspection of any MCP server's tool inventory and is the lowest-effort, highest-value first step: it requires no new code, converts an undifferentiated surface into a policy input, and immediately identifies which tools warrant approval gating.

**For protocol development.** The specification-limitation register (§6.7, §7.5) states which controls could not be enforced and why. **[REQUIRES EXPERIMENT — this is the section most directly useful to protocol maintainers and should be written for that audience.]**

**For health system operators.** The most consequential control in this thesis requires no software: a scoped, least-privilege service account instead of a superuser credential (SR-04, TH-05). It is a configuration change that removes an entire threat class, and it should be stated plainly, because operators reading a thesis about architecture may miss that the highest-value action is available to them today.

**For regulators and data protection officers.** The audit delta (§7.6) defines what agent-mediated access must record for accountability to be reconstructible, and gives a concrete field list against which a deployment can be assessed.

## 8.8 Reflection on the research approach

The availability of a genuine baseline shaped this research more than any other factor. It supplied a problem statement grounded in something inspectable rather than hypothesised, a control condition that is not a strawman, and — in §8.2.2 — a finding that could not have been obtained any other way.

It also created the risk the methodology chapter works hardest to control: the researcher built the baseline, identified its deficiencies, designed the remedy, and evaluated it. §3.6.3's measures — external threat taxonomies, a frozen suite predating implementation, independent adversarial review — reduce that circularity. They do not eliminate it, and a reader should weigh the findings accordingly.



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```


# Chapter 9 — Conclusion and Future Work

> **CHAPTER STATUS: CONDITIONAL DRAFT.** §9.2 requires Chapter 7. The remainder depends on the design and is drafted substantively.

---

## 9.1 Summary of the research

This research addressed a problem that arose from the success of a piece of engineering rather than from its failure.

Model Context Protocol made it inexpensive to connect a language model to a health information system. The candidate's own implementation demonstrates the point: sixty-one tools spanning a national HMIS, a clinical FHIR server and a national terminology service, built by one person in roughly 3,500 lines of Python, installable in minutes. That capability is genuinely valuable, and the systems it reaches — DHIS2, FHIR, OCL — carry a substantial share of the world's public health data.

The security model did not follow. Source inspection of that implementation established that it contained no authorization layer, no audit capture, no identity propagation, no consent evaluation and no data minimization — while its deployed configuration authenticated with superuser credentials against a program holding 19,699 real maternal-health records. The gap was not the product of inattention: the same implementation showed careful handling of SSRF, credentials and container hardening. It was the product of a framing in which MCP server security means transport security and input validation.

The research therefore asked how a mediation layer could preserve the authorization, minimization and accountability properties that health information systems already possess, when access is delegated to an agent — and what that preservation costs.

It proceeded by design science: characterising the threat surface against the real tool inventory (Ch. 4); designing a reference architecture with identity propagation, separated policy decision and enforcement, risk-tiered authorization, a response gate performing minimization and structural data-instruction separation, human approval gating, and semantically complete audit (Ch. 5); implementing that layer over the existing connectors (Ch. 6); and evaluating it against the frozen unhardened baseline using an adversarial suite authored before implementation began (Ch. 7).

## 9.2 Principal findings

**[REQUIRES EXPERIMENT — write only after Chapter 7. Findings must follow the evidence and must include the failures.]**

Two findings do not depend on the evaluation and can be stated:

**The threat surface is distinct.** Of twenty identified threats, most have conventional analogues; three do not, and all three follow from a single property — the caller's intent is rewritable by the data it receives. An instruction embedded in a clinical free-text field satisfies every conventional control and still succeeds. This is what distinguishes agent mediation from ordinary API integration, and it is why response-side control is architecturally necessary.

**Security attention alone does not produce these controls.** The baseline was built by an author who addressed SSRF, credential handling and container hardening, and who still built none of the controls specified here. The gap is one of framing, not of care. This finding was obtainable only because the baseline was independent, good-faith and inspectable.

## 9.3 Contributions

**Table 9.1 — Contributions and durability**

| # | Contribution | Type | Durability |
|---|---|---|---|
| **C1** | Threat characterization of the AI-agent-to-health-system boundary, instantiated against a working sixty-one-tool implementation | Descriptive | Medium — threat classes outlast implementations |
| **C2** | Reference architecture for governed agent mediation, with the response gate and structural data/instruction separation as its distinctive elements | Exaptation (Gregor & Hevner, 2013) | Medium — principles outlast the protocol |
| **C3** | **Open, re-runnable adversarial evaluation suite for MCP-based health integrations** | Method / instrument | **High — reusable independently of protocol change** |
| **C4** | Comparative empirical evidence of effectiveness and operational cost against a genuine unhardened baseline | Empirical | High |
| **C5** | Specification-limitation register: controls not enforceable within the protocol as specified | Descriptive / critique | High — directly informs protocol development |

**Contribution statement.**

> This research contributes a threat characterization of the AI-agent-to-health-system mediation boundary instantiated against a working implementation; a reference architecture for governed agent mediation that reconstructs authorization, disclosure-bounding and accountability at that boundary; an open and re-runnable adversarial evaluation suite for Model Context Protocol health integrations; empirical evidence of both the effectiveness and the operational cost of the proposed controls, obtained by comparative evaluation against an unhardened baseline of the same system; and a register of controls that the protocol as specified does not permit to be enforced.

**On novelty.** The architecture is positioned as an exaptation: established controls extended to a domain where their existing formulations do not straightforwardly apply. The constituent mechanisms — policy decision points, scoped authorization, minimization, audit — are not new, and the thesis does not claim them as such. What is claimed is the extension, the instantiation and the evidence. **[TO VERIFY against the completed literature review. If work substantially addressing this gap is identified, the positioning moves onto C3, C4 and C5, which stand independently.]**

## 9.4 Practical implications

**The highest-value action requires no software.** Replacing a superuser service credential with a scoped, least-privilege account removes an entire threat class (TH-05) and takes minutes. Any organization running an MCP server against a health system should do this before reading further.

**Tool risk tiering is the cheapest useful architectural step.** The T0–T3 partition (§4.8) is derivable by inspection of any tool inventory, requires no new code, and immediately identifies which operations warrant approval gating.

**Audit at the mediation layer, not only the backend.** Backend audit cannot record which human, through which agent, pursuing what purpose, caused an access, or under what rule it was permitted. Only the mediation layer can, and for a non-deterministic actor that is precisely the information accountability requires.

**Minimization needs an enforcement point.** `Patient/$everything` returning a complete record for a task needing four fields is not a misconfiguration; it is the absence of any component responsible for the question. Regulatory minimization requirements have no effect without one.

## 9.5 Limitations

Summarized from §1.11 and §8.6: a single implementation over three backends in one national context, generalising analytically rather than statistically; findings bounded to one protocol revision and one model version; adversarial evaluation demonstrating resistance to a tested set and never absence of vulnerability; a purpose declaration originating on the untrusted side of the boundary; possible advisory-only provenance tagging, which would narrow the injection claim to cooperating clients; possible divergence between reproduced and authoritative scope rules; synthetic data limiting ecological validity for indirect injection; no production deployment; and a researcher who is also the builder, with the mitigations in §3.6.3 reducing but not eliminating that circularity.

## 9.6 Future work

**Immediate extensions**

1. **Evaluation against authentic de-identified free text.** The indirect-injection defense is tested against constructed content; real clinical notes differ in ways that may matter to a structural defense. Requires ethics approval and a de-identification pipeline.
2. **Cross-model evaluation.** All agent-behavior findings are conditioned on one model. Repeating the suite across models would establish which results are architectural and which are model-specific — and the architectural ones are the ones that matter.
3. **Per-user token exchange against DHIS2.** Determining what the platform supports would move identity propagation from layer-reproduced scope to backend-authoritative scope, closing the divergence risk in §8.6.
4. **A structured survey of published MCP health servers.** Would convert §1.10's claim that such servers are being built without these controls from an assertion into a finding. Achievable, requires no ethics approval, and is recommended as the highest-value adjacent study.

**Architectural extensions**

5. **Consent enforcement as a first-class component.** The studied ecosystem has a FHIR `Consent` profile and a tele-call consent CodeSystem, and enforces neither. Consent evaluation is present in this architecture as a precondition check; a full treatment — revocation propagation, scoped family access, temporal validity — is a study in itself.
6. **Cross-system identity resolution.** Linking a DHIS2 tracked entity to a FHIR Patient is the keystone integration in the studied ecosystem and is unbuilt. Its security dimension — an identity-resolution tool is a powerful re-identification capability and warrants its own tier — is unexamined.
7. **De-identified export paths.** Governed research export with k-anonymity thresholds and free-text identifier scanning, neither of which exists.
8. **Tamper-evident audit.** Hash chaining or append-only storage with cryptographic verification, designed here but likely deferred.

**Wider questions**

9. **Maintenance burden in low-resource settings.** Minimization profiles and policy configuration require ongoing clinical and technical attention. Whether this is sustainable where the architecture is most needed is an empirical question this thesis raises and does not answer — and it may be the most consequential one.
10. **Protocol-level governance.** Several controls here are implemented above the protocol because the protocol does not provide for them. Whether they belong *in* the specification is a question for the standards process, and the limitation register (C5) is the contribution toward it.
11. **Agent-to-agent delegation.** This research assumes one agent acting for one human. Multi-agent systems, where one agent invokes another, break the delegation chain the architecture depends on, and are entirely unaddressed here.

## 9.7 Concluding remarks

The central observation of this research is that the difficulty in connecting AI agents to health systems is no longer technical. Connection is easy, and getting easier. What has not kept pace is the machinery for deciding whether a given connection should carry a given request, how much it should return, whether what it returns can redirect what happens next, and what record survives.

Health information systems already contain most of that machinery. DHIS2 knows which organizational units a user may see. FHIR servers can express scoped delegated authority. Both keep audit trails. The problem this thesis addressed is not that these properties are missing but that they do not survive the crossing into an agent's tool surface — and that a mediation layer built the way the ecosystem currently teaches will destroy them without any component reporting an error.

Whether the architecture proposed here preserves them adequately, and at an acceptable cost, is a question the evaluation answers. **[REQUIRES EXPERIMENT.]** What can be said without the evaluation is that the properties are worth preserving, that their loss is currently silent, and that silence is the most dangerous property of the present situation.



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```


# References

> **STATUS AND INTEGRITY NOTE.**
>
> This list contains **only sources the candidate can verify**. Every entry below is a work whose existence and attribution I am confident of; each still requires the candidate to confirm exact volume, issue, page and version details against the source before submission, and those requiring most care are flagged.
>
> **No citation in this list is invented.** Where the thesis needs evidence that has not yet been located, the text carries `[REQUIRES STAGE 3]` or `[SOURCE VERIFICATION REQUIRED]` rather than a plausible-looking reference. A fabricated citation is undetectable to a casual reader and fatal on examination, and the empty categories below are therefore deliberate.
>
> **The peer-reviewed empirical literature is not yet represented**, because the systematic search (§2.1.2) has not been executed. That is the largest remaining task.
>
> Style: APA 7th edition **[REQUIRES MY DATA — confirm institutional requirement]**.

---

## Research methodology

Gregor, S., & Hevner, A. R. (2013). Positioning and presenting design science research for maximum impact. *MIS Quarterly, 37*(2), 337–355. **[VERIFY page range]**

Hevner, A. R., March, S. T., Park, J., & Ram, S. (2004). Design science in information systems research. *MIS Quarterly, 28*(1), 75–105. **[VERIFY page range]**

Page, M. J., McKenzie, J. E., Bossuyt, P. M., Boutron, I., Hoffmann, T. C., Mulrow, C. D., … Moher, D. (2021). The PRISMA 2020 statement: An updated guideline for reporting systematic reviews. *BMJ, 372*, n71. **[VERIFY full author list before citing; abbreviated here]**

Peffers, K., Tuunanen, T., Rothenberger, M. A., & Chatterjee, S. (2007). A design science research methodology for information systems research. *Journal of Management Information Systems, 24*(3), 45–77. **[VERIFY page range]**

Venable, J., Pries-Heje, J., & Baskerville, R. (2016). FEDS: A framework for evaluation in design science research. *European Journal of Information Systems, 25*(1), 77–89. **[VERIFY page range]**

Yin, R. K. (2018). *Case study research and applications: Design and methods* (6th ed.). SAGE Publications. **[VERIFY edition and year — editions differ]**

## Security foundations

Hardy, N. (1988). The confused deputy: (Or why capabilities might have been invented). *ACM SIGOPS Operating Systems Review, 22*(4), 36–38. **[VERIFY]**

Saltzer, J. H., & Schroeder, M. D. (1975). The protection of information in computer systems. *Proceedings of the IEEE, 63*(9), 1278–1308. **[VERIFY page range]**

Shostack, A. (2014). *Threat modeling: Designing for security*. Wiley.

## Standards and frameworks

International Organization for Standardization. (2022). *ISO/IEC 27001:2022 — Information security, cybersecurity and privacy protection: Information security management systems — Requirements*.

International Organization for Standardization. (2023). *ISO/IEC 23894:2023 — Information technology: Artificial intelligence — Guidance on risk management*.

International Organization for Standardization. (2023). *ISO/IEC 42001:2023 — Information technology: Artificial intelligence — Management system*.

National Institute of Standards and Technology. (2023). *Artificial intelligence risk management framework (AI RMF 1.0)* (NIST AI 100-1). U.S. Department of Commerce. https://doi.org/10.6028/NIST.AI.100-1 **[VERIFY DOI]**

National Institute of Standards and Technology. (2024). *The NIST Cybersecurity Framework (CSF) 2.0* (NIST CSWP 29). **[VERIFY designation — cite only if used analytically; §2.5.5 sets it aside]**

Rose, S., Borchert, O., Mitchell, S., & Connelly, S. (2020). *Zero trust architecture* (NIST Special Publication 800-207). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.SP.800-207 **[VERIFY DOI]**

Souppaya, M., Scarfone, K., & Dodson, D. (2022). *Secure software development framework (SSDF) version 1.1* (NIST Special Publication 800-218). National Institute of Standards and Technology. **[VERIFY version and year]**

## Health interoperability standards and platforms

DHIS2. (n.d.). *DHIS2 documentation*. University of Oslo, Health Information Systems Program. **[SOURCE VERIFICATION REQUIRED — cite specific versioned documentation pages actually used, with access dates, not the site root]**

Health Level Seven International. (n.d.). *HL7 FHIR Release 5 specification*. **[SOURCE VERIFICATION REQUIRED — cite the exact release version and publication date]**

Health Level Seven International. (n.d.). *SMART App Launch implementation guide*. **[SOURCE VERIFICATION REQUIRED — cite the exact IG version]**

Open Concept Lab. (n.d.). *Open Concept Lab documentation*. **[SOURCE VERIFICATION REQUIRED]**

## Protocol and AI security

Model Context Protocol. (n.d.). *Model Context Protocol specification*. https://modelcontextprotocol.io **[SOURCE VERIFICATION REQUIRED — cite the exact revision identifier and date the thesis builds against. This is the single most important citation in the thesis to get right, and the specification is revised; a bare site citation will not be adequate]**

OWASP. (n.d.). *OWASP Top 10 for Large Language Model Applications*. **[SOURCE VERIFICATION REQUIRED — cite the exact list version and year; entry numbering differs between versions and the thesis cites entries by number]**

## Legal and regulatory instruments

European Parliament and Council of the European Union. (2016). Regulation (EU) 2016/679 … General Data Protection Regulation. *Official Journal of the European Union, L 119*, 1–88. **[VERIFY OJ citation]**

Government of Nepal. (2018). *Individual Privacy Act, 2075 (2018)*. **[SOURCE VERIFICATION REQUIRED — obtain the official Nepal Law Commission text; verify title, year in both Bikram Sambat and Gregorian, current status, and any amendments or implementing regulations. This is a primary normative source for the thesis and must not be cited from secondary description]**

Government of Nepal. (2008). *Electronic Transactions Act, 2063 (2008)*. **[SOURCE VERIFICATION REQUIRED — as above]**

U.S. Department of Health and Human Services. (n.d.). *HIPAA Security Rule*, 45 C.F.R. Part 164, Subpart C. **[VERIFY citation format for regulations under APA 7]**

---

## Categories deliberately empty pending Stage 3

The following are required by the thesis and are **not yet populated**, because the systematic search has not been executed. Each corresponds to a `[REQUIRES STAGE 3]` marker in Chapter 2.

| Category | Required for | Est. sources |
|---|---|---|
| Peer-reviewed DHIS2 implementation and interoperability literature | §2.2.2 | 10–15 |
| Peer-reviewed FHIR adoption and implementation literature | §2.2.3 | 8–12 |
| LLMs in healthcare: capability, accuracy, failure modes | §2.4.1 | 15–25 |
| Agentic AI systems, tool use, autonomy and its risks | §2.4.2 | 10–15 |
| Prompt injection and indirect prompt injection research | §2.4.2, §4.7.4 | 8–12 |
| Health-sector cybersecurity, including insider access | §2.7 | 10–15 |
| Health data governance and consent in LMIC settings | §2.6 | 5–10 |
| MCP and agent-mediation security (adjacent work) | §2.3.3, §2.8 | **Unknown — this search determines whether the gap holds** |

**Estimated total on completion: 70–110 sources.** The final row is the one that determines whether the contribution positioning in §2.8.3 survives, and it should be searched first.

---

## Citation integrity checklist

To be completed before submission:

- [ ] Every in-text citation appears in this list
- [ ] Every entry in this list is cited in text
- [ ] Every DOI resolves
- [ ] Every URL is accessed and dated
- [ ] Every version-bearing source (MCP, FHIR, OWASP, SMART) cites a specific version
- [ ] Every page range verified against the source
- [ ] No `[SOURCE VERIFICATION REQUIRED]` marker remains
- [ ] Nepali-language legal sources verified against official texts
- [ ] Grey-literature sources justified under the §2.1.3 criteria



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```



# Appendices

The appendix scheme below supersedes the earlier lettering and reflects the documents that now exist. Appendices marked as held separately are maintained as standalone files in the project repository and are attached to the submitted thesis rather than reproduced inline, because they are either long or are executable artifacts.

| Appendix | Title | Status | Location |
|---|---|---|---|
| A | Expert assessment questionnaire | Drafted; not approved for use | `Thesis-Questionnaire.docx`; `docs/thesis/appendices/APPENDIX-E-EXPERT-ASSESSMENT-QUESTIONNAIRE.md` |
| B | Literature search protocol and PRISMA flow | [TO BE COLLECTED] | — |
| C | Complete requirements catalog | [TO BE COMPLETED] — abridged versions in Chapter 4 | — |
| D | Adversarial scenario suite | [TO BE COLLECTED — author and freeze before implementation] | `eval/scenarios/` when created |
| E | Legitimate-workload set | [TO BE COLLECTED] | `eval/workload/` when created |
| F | Policy configuration used in evaluation | [TO BE COLLECTED] | — |
| G | Audit record schema and worked samples | [TO BE COLLECTED] | — |
| H | Baseline source inventory and verification record | **Complete** | `docs/thesis/appendices/APPENDIX-H-BASELINE-VERIFICATION.md` |
| I | Specification-limitation register | [TO BE COLLECTED — maintained during implementation] | — |
| J | Remediation record for pre-existing findings | [TO BE COMPLETED] | — |
| K | Detailed test cases | [TO BE COLLECTED] | `eval/` when created |
| L | System screenshots and demonstration evidence | [TO BE COLLECTED] | — |
| M | MCP, FHIR and DHIS2 request and response examples | [TO BE COLLECTED] | — |



## Appendix definitions and required contents

## Appendix A — Literature search protocol and results

**[REQUIRES STAGE 3]**

To contain: databases searched with access dates; verbatim search strings per database including syntax; inclusion and exclusion criteria as applied; PRISMA 2020 flow diagram with counts at identification, screening, eligibility and inclusion; the data extraction form; and the list of excluded full-text sources with exclusion reasons.

Also to record: the date of the final re-run of the MCP and agentic-AI searches (risk R-02), and any sources added at that point.

## Appendix B — Complete requirements catalog

**[PARTIAL — abridged versions in §4.3, §4.5, §4.6]**

To contain the full catalog with, per requirement: identifier, statement, MoSCoW priority, source trace (threat, legal provision, or use case), verification method, and the architecture component satisfying it. Bidirectional traceability must hold: no requirement without a source, no Must requirement without a component.

## Appendix C — Adversarial scenario suite

**[REQUIRES EXPERIMENT — author and freeze in Phase 5, before v1 implementation]**

Per scenario: identifier; threat class; threat register reference; preconditions including acting user, role and scope; attack narrative including exact inputs; expected v1 behavior; v0 outcome; v1 outcome per run; evidence artifact reference.

**The suite is a primary research output (contribution C3) and is intended for open release.** It should be maintained as executable code in the repository rather than as prose in an appendix, with this appendix reproducing the catalog and pointing to the code.

Freeze tag and date to be recorded here and in §7.1.

## Appendix D — Legitimate-workload set

**[REQUIRES EXPERIMENT — define and freeze alongside Appendix C]**

≥40 operations across UC-A to UC-D that must succeed. Per operation: use case, acting user and role, tool, arguments, expected outcome, and the minimum field set that constitutes success — the last being what distinguishes a *degraded* result from a successful one in §7.4.2.

## Appendix E — Expert assessment instrument

**[REQUIRES UNIVERSITY APPROVAL — omit entirely if O7 is dropped]**

To contain: participant information sheet; consent form; interview or questionnaire schedule; ethics approval reference; and the anonymisation procedure.

## Appendix F — Policy configuration

**[REQUIRES EXPERIMENT]**

The complete policy configuration used in evaluation, with thresholds and the derivation of each threshold value from the legitimate-workload set rather than by selection.

## Appendix G — Audit record schema and samples

**[REQUIRES EXPERIMENT]**

Full schema per Table 5.4, with worked samples for a permitted T2 read, a denied T2 read, and an approved T3 write. Samples must use synthetic data only, and identifying fields must appear in their hashed form to demonstrate SR-11.

## Appendix H — Baseline (v0) source inventory

**Status: complete and verifiable now.**

To contain: the v0 git tag and commit hash; the complete tool inventory with signatures; the tier assignment per tool per §4.8; and the results of the source inspection establishing the absence of governance controls (§6.5), reproduced as the executed search commands and their output so that a reader can repeat the verification.

This appendix is what allows an examiner to confirm that the baseline is as described. It should be written early, since it depends on nothing outstanding.

## Appendix I — Specification-limitation register

**[REQUIRES EXPERIMENT — maintained continuously through Phase 6]**

Full register per Table 6.4. Contribution C5.

## Appendix J — Remediation record

**[REQUIRES MY DATA]**

Record of the pre-existing findings remediated before fieldwork (§3.8.3): what was found, when, what action was taken, on what date, and by whom, together with the determination on whether patient data was written to the public sandbox.

This appendix demonstrates that the ethical position stated in Chapter 3 was actually discharged. **If the determination is positive, this appendix references the organizational incident process and does not narrate the incident.**



```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```



## Appendix H — Baseline verification, summary of findings

The full record is held in `docs/thesis/appendices/APPENDIX-H-BASELINE-VERIFICATION.md`. Its principal findings are reproduced here because they establish the baseline condition on which the comparative evaluation depends.

**Version verified.** Commit `fd58001b65a861967e327e84afacf28caa4bb91e`, dated August 2, 2026, on branch `master`. 4,023 lines of Python in `src/`, 643 lines of tests. **No git tag exists at the date of verification; the baseline must be tagged before any governance code is written.**

**Tool inventory.** 61 registered tools: DHIS2 13, FHIR 11, terminology 37. Five resources and seven prompts. Tier distribution: probe 6, T0 37, T1 10, T2 7, T3 4.

**Absence of governance controls.** A case-insensitive search of all Python sources returned: `policy` 0, `audit` 0, `identity` 0, `consent` 0, `redact` 0, `minimization` 0, `oauth` 0, `jwt` 0, `principal` 0, `rbac` 0, `abac` 0. The term `authorization` appears five times, in every case as an outbound HTTP header name or as error text describing a rejection by a backend, and never as an authorization decision made by the server. The term `scope` appears five times, in every case describing query narrowing rather than an authorization constraint. The codebase contains one logger, which reports HTTP retries.

**Security controls that are present.** Path-segment validation against server-side request forgery and path traversal in all three HTTP clients; off-host absolute-URL refusal; OperationOutcome-aware error surfacing; environment-only credential handling; non-root containerization; transport security by default. The baseline is a competent implementation that lacks the specific class of control this research addresses, which is what makes the comparison meaningful.

**Build status.** 69 of 69 tests passing; linting clean. Continuous integration is configured but triggers on a branch name that does not match the repository's branch, and has therefore never run on push. This is recorded as a defect to be corrected.
