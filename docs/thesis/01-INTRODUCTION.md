# Chapter 1 — Introduction

## 1.1 Background

Health information systems in low- and middle-income countries are plural by construction rather than by accident. A national health management information system aggregates routine service statistics from facilities; clinical systems hold longitudinal patient records; terminology services mediate semantic comparability between them; and a long tail of programme-specific applications operates alongside all three, often serving populations that the national systems reach imperfectly.

Nepal exemplifies this pattern. The national HMIS is built on DHIS2, the open-source platform used as the national health information system in more than eighty countries. Clinical data is increasingly exposed through HL7 FHIR, the current generation of health data exchange standards. A national terminology service, hosted on Open Concept Lab infrastructure at `ocl.hmis.gov.np`, publishes SNOMED CT, ICD-11 and a set of Nepali national dictionaries covering medicines, recording and reporting metadata, indicators, facilities and administrative divisions. Programme-level systems — including the maternal-health counselling programme that provides this study's operational grounding — sit on top of these, holding data of a specificity and sensitivity that the aggregate national picture does not.

Interoperability research and practice in this setting has concentrated, appropriately, on moving data between such systems: REST APIs, FHIR resources and profiles, mediation engines, mapping and transformation pipelines, and terminology services to make codes comparable across boundaries. That work assumes a particular kind of consumer — a software application, integrating against a documented contract, whose behaviour is determined by its own source code and is therefore inspectable, testable and fixed at the time of deployment.

### 1.1.1 A different kind of consumer

Large language models have introduced a consumer that does not fit this assumption. An AI agent does not integrate against a fixed contract at development time. It discovers available capabilities at runtime, selects among them according to instructions expressed in natural language, and composes sequences of calls that no developer specified. Its behaviour is determined not by code but by text — and by text arriving from multiple sources of differing trustworthiness.

Model Context Protocol was introduced to standardise this discovery-and-invocation surface. An MCP server exposes *tools* (invocable operations), *resources* (retrievable context) and *prompts* (reusable workflows) to any conformant client, so that an AI application need not implement a bespoke integration for every system it must reach. Adoption in healthcare has been rapid, and the reason is straightforward: the marginal cost of exposing a health system to an AI assistant fell to a level a single developer could bear.

### 1.1.2 The artefact that grounds this study

That claim is not made abstractly. It is demonstrated by the artefact this research takes as its object of study.

The candidate implemented an MCP server exposing three health systems to AI clients: a DHIS2 instance, a FHIR R5 server, and Nepal's Open Concept Lab. The implementation comprises sixty-one registered tools, four resources and six prompts across approximately 3,500 lines of Python, with a test suite, continuous integration, containerisation, and both local and remote transports. It was built by one person. It works.

| Connector | Tools | Operations |
|---|---:|---|
| DHIS2 | 13 | Connection, metadata discovery, organisational units, datasets, programmes, aggregate analytics, tracker events and enrolments — read-only |
| FHIR R5 | 11 | Connection, capability discovery, generic search, read, create, update, patch, delete, `$validate`, `Patient/$everything`, bundle export |
| Terminology (OCL) | 37 | System, organisations, sources, collections, concept search and lookup, mappings, translation, validation, unified search, lexical similarity services — read-only |

Building the connection was the easy part. What follows is an account of what was not built, why its absence matters more than the connection's presence, and what it would take to remedy.

## 1.2 The interoperability problem restated for agents

Traditional interoperability answers the question *how do two systems exchange data*. Agent-mediated access raises four further questions that traditional mechanisms were never designed to answer:

1. **On whose authority** is this data being retrieved?
2. **How much** of it does the requesting task actually require?
3. **What prevents** the retrieved data from redirecting the agent's subsequent behaviour?
4. **What record survives** that allows the organisation to reconstruct what happened?

These are not exotic questions. Health information systems already answer them internally. DHIS2 enforces per-user sharing settings, role assignments and organisational-unit scoping, and maintains its own audit trail. FHIR servers support the SMART on FHIR authorisation framework, scoped access tokens, and the `AuditEvent` resource. The systems possess the properties. The problem is what happens to those properties at the agent boundary.

## 1.3 The rise of AI agents and the Model Context Protocol

MCP standardises the interface between an AI application and external capabilities. In its architecture, a *host* application embeds one or more *clients*, each maintaining a session with a *server* that exposes tools, resources and prompts over a defined transport. The protocol's contribution is genuine: it replaces the combinatorial problem of integrating every AI application with every system by a linear one, in which each system is exposed once.

The protocol's authorisation provisions have developed since initial release, converging on transport-level authentication using an OAuth 2.1 resource-server pattern. **[SOURCE VERIFICATION REQUIRED — cite the exact specification revision, dated, that this thesis builds against, and characterise its authorisation provisions from the specification text rather than from secondary description.]**

What the specification addresses is whether a client may establish a session with a server. What it does not address — and what this thesis is about — is what happens after that session is established: whether a particular acting human may invoke a particular tool, how much data that tool should return, whether the returned data can influence what happens next, and what record is kept.

## 1.4 The security and privacy problem

Four properties are lost when access to a health system is mediated by an agent through a server built in the conventional manner.

### 1.4.1 Authorisation collapses to a single principal

An MCP server holds credentials for its backend. Every request it makes is presented to that backend as one principal, regardless of which human initiated the interaction. Per-user authorisation implemented correctly in the backend ceases to have effect: DHIS2's sharing rules and organisational-unit scoping, and a FHIR server's SMART scopes, all evaluate against the service account rather than the person.

The severity depends on how that account is privileged. In the deployment documented in the candidate's use-case analysis, the account was the instance superuser, against a programme holding **19,699 enrolled maternal-health records** including names, contact details, addresses, geographic coordinates, HIV and tuberculosis status, and obstetric histories — while the server's DHIS2 tool surface was entirely read-only and required none of that authority.

### 1.4.2 Least privilege is not expressible

The protocol provides no standard means to state that a given acting user may invoke aggregate analytics but not individual record retrieval, or may read but not write. In the absence of such expression, the operative privilege is the union of everything the service credential permits and every tool the server registers. Saltzer and Schroeder's (1975) least-privilege principle has no point of application.

### 1.4.3 Disclosure is unbounded by the task

A tool such as `Patient/$everything` returns a complete clinical record. A task requiring an estimated delivery date and two outstanding protocol items receives — and places into a model's context window, from which it may be summarised, transmitted or retained — the entire record. Neither the GDPR data-minimisation principle (Art. 5(1)(c)) nor the HIPAA minimum-necessary standard has an enforcement point at which to act, because no component in the path is responsible for deciding what the task actually needed.

### 1.4.4 The audit chain breaks semantically

The backend records that a service account read a resource. It cannot record which human, acting through which agent, pursuing which task, caused that read; whether an authorisation decision was made; or under what rule. The distinction is not pedantic. For a class of actor whose behaviour is non-deterministic and whose instructions may originate in the data it retrieves, accountability requires precisely the information that is lost.

### 1.4.5 Why this is not conventional API security

**Table 1.1 — Conventional API client versus LLM agent**

| Property | Conventional API client | LLM agent via MCP |
|---|---|---|
| Caller intent | Fixed in code; reviewable and testable | Determined at runtime by natural-language input |
| Source of instruction | The application's own logic | Any text in the context window, **including retrieved clinical data** |
| Call sequence | Deterministic and reproducible | Emergent; not reproducible across runs |
| Confused-deputy exposure (Hardy, 1988) | Bounded — the deputy's behaviour is fixed | Unbounded — the deputy can be persuaded by its inputs |
| Meaning of an audit entry | "Application X read resource Y" | "Something caused resource Y to be read" — intent unrecoverable unless captured at the boundary |

The final row has a concrete instantiation in the studied context. The counselling programme stores call remarks and counsellor suggestions in free-text `LONG_TEXT` fields, written by humans in mixed English and Romanised Nepali. To an agent, that text is indistinguishable in kind from its own instructions. **The clinical record is itself an injection surface.** No amount of transport security, credential rotation or rate limiting addresses this, because the attack arrives inside legitimately authorised, correctly transmitted, clinically genuine data.

## 1.5 Research gap

The reviewed literature addresses health-system interoperability for deterministic clients, and AI-security risk at the level of general frameworks and model-level behaviour. It indicates limited empirical work on the architectural boundary between the two: how per-user authorisation, task-bounded disclosure and semantically complete auditability from an existing health information system can be preserved when access is delegated to an autonomous agent, and limited comparative evaluation of such controls against a working implementation.

This statement is provisional pending the search protocol executed in Chapter 2, and is restated there in the form the evidence supports. **The thesis does not assert at any point that the problem is unaddressed in the literature.** Model Context Protocol is approximately two years old and its surrounding ecosystem develops continuously; adjacent work should be expected and is actively sought.

## 1.6 Problem statement

> Health information systems implement per-user authorisation, scoping and audit that are not preserved when access is mediated by an autonomous AI agent through a Model Context Protocol server. The protocol standardises capability discovery and invocation but does not address per-tool authorisation, task-bounded disclosure, resistance to instructions embedded in retrieved data, or semantically complete accountability. No established architectural pattern reconstructs these properties at the agent boundary, and there is limited empirical evidence of the effectiveness or the operational cost of doing so.

## 1.7 Research questions

**Main research question**

> How can a Model Context Protocol mediation layer preserve the authorisation, data-minimisation and auditability properties of underlying health information systems when access is delegated to autonomous AI agents, and at what cost to functionality and performance?

Two constructions are deliberate. *Preserve* establishes a measurable comparison against a defined baseline rather than an absolute security claim, which could not be substantiated. *At what cost* obliges a trade-off analysis.

**Sub-questions**

- **RQ1** What threat classes arise at the AI-agent-to-health-system mediation boundary, and how do they differ from those in conventional health-system API integration?
- **RQ2** What architectural components are required to re-establish per-user authorisation, least privilege, task-bounded disclosure and semantically complete audit at that boundary, across heterogeneous backends?
- **RQ3** To what extent can those components be implemented within the constraints of the Model Context Protocol as specified, and where does the protocol prevent or weaken enforcement?
- **RQ4** How effectively does the implemented layer prevent unauthorised access, scope escalation, over-retrieval, unauthorised modification and injection-mediated instruction, relative to the unhardened baseline?
- **RQ5** What latency, functional-coverage and false-positive costs does the governance layer impose?
- **RQ6** To what extent does the architecture generalise beyond the studied backends, and what are its boundary conditions in low-resource national health systems?

## 1.8 Research objectives

**General objective.** To design, implement and evaluate a governance and security mediation layer for Model Context Protocol access to digital health systems, which preserves the authorisation, data-minimisation and auditability properties of underlying DHIS2, FHIR and terminology services, and to characterise both its effectiveness and its operational cost against an unhardened baseline of the same system.

**Table 1.2 — Research questions mapped to objectives, methods and chapters**

| RQ | Objective | Method | Output | Ch. |
|---|---|---|---|---|
| RQ1 | **O1** Characterise the threat surface of the existing implementation | Adapted STRIDE; OWASP LLM Top 10 and NIST AI RMF mapping | Threat register (≥20 threats) | 4 |
| RQ1,2 | **O2** Derive requirements from threats, law and documented use cases | MoSCoW prioritisation with bidirectional traceability | Requirements catalogue | 4 |
| RQ2 | **O3** Design the reference architecture | DSR artefact construction | Architecture specification; 8–10 figures | 5 |
| RQ3 | **O4** Implement as enforcing middleware | Prototype development; continuous limitation recording | Code; ≥90% mediation coverage; limitation register | 6 |
| RQ4 | **O5** Construct and execute the adversarial suite against v0 and v1 | ≥30 scenarios, frozen before implementation | Results matrix | 7 |
| RQ5 | **O6** Measure latency and false-positive cost | ≥100 paired invocations per tier; ≥40 legitimate operations | Distributions; FP rate | 7 |
| RQ6 | **O7** *(optional)* Structured expert assessment | 3–5 practitioners | Qualitative synthesis | 7,8 |

O7 is formally designated as the descoping candidate. Objectives O1–O6 constitute a complete and defensible study without it.

## 1.9 Scope and delimitations

**In scope.** The mediation boundary between MCP client and DHIS2, FHIR R5 and OCL backends; the sixty-one implemented tools as the concrete object of study; controls for identity propagation, tool-level authorisation, backend credential scoping, response minimisation, structured audit, human-approval gating and injection-resistant response handling; threat modelling and adversarial evaluation of those controls; read paths across all three connectors and one narrow validated write path.

**Out of scope.** Model training, fine-tuning or any model-internal defence — this research governs the boundary, not the model. Clinical validity of agent output. Autonomous clinical action, diagnosis or treatment recommendation. Production hardening including hardware key management, SIEM integration, network segmentation and disaster recovery, which are designed but not implemented. Replacement of any existing health information system. Formal certification or compliance attestation of any kind. **Deployment to, or evaluation against, the live production instance** — an ethics boundary rather than a scoping preference, addressed in §3.8.

## 1.10 Significance

**For practice.** MCP servers exposing health data are being built now, in numbers, largely without the controls this thesis specifies. A reference architecture and an executable evaluation suite give implementers something to build against and to test with.

**For the protocol.** The specification-limitation register (RQ3) documents controls that cannot be enforced within the protocol as specified. This is directly useful to protocol development and is reported as a finding rather than as an implementation shortcoming.

**For health systems in low-resource settings.** The systems studied — DHIS2, FHIR, OCL — are the systems on which a substantial proportion of the world's public health data infrastructure runs. Governance patterns that assume commercial EHR infrastructure and dedicated security staffing transfer poorly. This research addresses the configuration that actually predominates.

**For research method.** The availability of a genuine, good-faith baseline artefact lacking the property under investigation is uncommon in design-science work, and permits a comparison that is not against a strawman.

## 1.11 Limitations

Stated in summary here and revisited in §8.6 and §9.5.

The study examines a single implementation over three backends in one national context, and generalises analytically rather than statistically. It builds against a specification revised during candidature, so all findings are version-dated. Adversarial evaluation demonstrates resistance to a tested attack set and can never establish absence of vulnerability. All agent-behaviour findings are conditioned on a specific model and client version. Synthetic data constrains ecological validity, most acutely for indirect injection, where authentic clinical free text is the realistic vector. There is no production deployment. If the optional expert assessment proceeds, three to five participants is indicative and not representative. Finally, the terminology similarity tooling in the baseline is lexical rather than semantic, as the implementation's own documentation states and as this thesis restates wherever those tools are discussed.

## 1.12 Organisation of the thesis

**Chapter 2** reviews the literature across health interoperability, DHIS2 and FHIR, Model Context Protocol, AI agents in healthcare, AI security frameworks and health cybersecurity, and states the gap in evidence-based terms. **Chapter 3** presents the design-science methodology, the baseline–treatment evaluation design, and the ethical framework. **Chapter 4** derives requirements and presents the threat register. **Chapter 5** presents the proposed architecture — the principal technical contribution. **Chapter 6** documents the prototype, separating what is implemented from what is designed. **Chapter 7** reports the evaluation. **Chapter 8** discusses the findings against the literature and the research questions. **Chapter 9** concludes and identifies future research.
