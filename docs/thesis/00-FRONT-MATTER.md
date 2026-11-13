# Design and Evaluation of an MCP-Based Governance Framework for Secure AI-Agent Access to Interoperable Digital Health Systems in Nepal

---

**Submitted in partial fulfilment of the requirements for the degree of**
**Master of Health Informatics**

**Candidate:** RC Poudel
**Supervisor:** [REQUIRES MY DATA]
**Institution:** [REQUIRES MY DATA]
**Department:** [REQUIRES MY DATA]
**Submission date:** [REQUIRES MY DATA]

---

## Declaration

[REQUIRES MY DATA — insert institutional declaration of originality. Confirm the wording required by your regulations, and whether a separate AI-use declaration is required. If your institution requires disclosure of generative-AI assistance in preparing the manuscript, that disclosure must be made accurately and completely.]

---

## Abstract

**[DRAFT — the results sentences are provisional and must be rewritten once Chapters 6 and 7 are executed. They are written here as structural placeholders and contain no figures.]**

Model Context Protocol (MCP) has substantially reduced the cost of connecting large language models to health information systems. Servers exposing national health management information systems, clinical data repositories and terminology services to AI agents can now be built by a single developer in a few thousand lines of code. The security model has not kept pace. Such servers characteristically authenticate to backend systems with a single credential, register every capability for any client that can reach them, do not carry the identity of the human on whose behalf the agent acts, and retain no record of what was accessed. Where the backend enforces per-user authorisation, organisational scoping and its own audit trail — as DHIS2 instances and FHIR servers do — the mediating server collapses those controls into the permissions of one service account and severs the audit chain, at precisely the boundary at which a non-deterministic and prompt-injectable actor is introduced.

This thesis designs, implements and evaluates a governance and security mediation layer intended to reconstruct those properties at the agent boundary. The research follows Design Science Research. Its distinguishing methodological feature is the availability of a genuine baseline: an existing, functioning sixty-one-tool MCP server spanning DHIS2, HL7 FHIR R5 and Nepal's Open Concept Lab terminology service, built in good faith by the candidate and subsequently found — by source inspection — to contain no authorisation layer, no audit capture, no policy enforcement point and no data minimisation. This artefact is frozen as the baseline condition (v0) and compared against the same system with the governance layer applied (v1), using an adversarial evaluation suite authored and frozen before implementation began.

The proposed architecture specifies identity propagation, a separated policy decision and enforcement point, risk-tiered tool authorisation, a response gate performing task-bounded minimisation, structural separation of retrieved data from agent instruction, human-approval gating for consequential operations, and an append-only audit sink recording both permitted and denied interactions. Four demonstration use cases exercise distinct control paths across aggregate analytics, individual clinical retrieval, terminology mapping under an embedded-instruction probe, and a governed write.

Evaluation compares the two versions across control effectiveness, added latency, false-positive blocking of legitimate operations, mediation coverage and audit completeness. **[REQUIRES EXPERIMENT — insert the effectiveness result, the cost result, and the specification-limitation finding once Phases 6–8 are complete. Do not draft numbers here in advance.]**

The thesis contributes a threat characterisation of the AI-agent-to-health-system mediation boundary instantiated against a working implementation; a reference architecture positioned as an exaptation of established security controls into a domain where their existing formulations do not straightforwardly apply; an open and re-runnable adversarial evaluation suite for MCP-based health integrations; comparative empirical evidence of both the effectiveness and the operational cost of the proposed controls; and a register of controls that the protocol as specified does not permit to be enforced.

**Word count:** [REQUIRES MY DATA]

---

## Keywords

health information interoperability · Model Context Protocol · AI agents · large language models · DHIS2 · HL7 FHIR · zero trust architecture · data minimisation · auditability · prompt injection · design science research · digital health governance · Nepal

---

## Acknowledgements

[REQUIRES MY DATA]

---

## Table of Contents

| Ch. | Title | Status |
|---|---|---|
| — | Front matter, abstract, declaration | Draft |
| 1 | Introduction | Draft — substantive |
| 2 | Literature Review | **Skeleton — requires Stage 3 search execution** |
| 3 | Research Methodology | Draft — substantive |
| 4 | Requirements and Threat Analysis | Draft — substantive; threat register requires completion |
| 5 | Proposed Architecture | Draft — substantive |
| 6 | Prototype Implementation | Baseline documented; governance layer implemented (see `docs/architecture/`); §6.7 register populated; §6.5–6.6 design text not yet revised against the code |
| 7 | Evaluation and Results | Synthetic-environment results reported (8 Nov 2026); model-in-the-loop, live environment, independent review and expert assessment still open |
| 8 | Discussion | Conditional draft — depends on Ch. 7 |
| 9 | Conclusion and Future Work | Conditional draft — depends on Ch. 7 |
| — | References | Verified primaries only; empirical literature pending Stage 3 |
| — | Appendices | Partial |
| — | Examiner-style critical review | Complete |

---

## Abbreviations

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
| MoSCoW | Must / Should / Could / Won't (prioritisation) |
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

## List of Figures

Every figure below is an original work by the candidate unless a source is stated. No figure is attributed to a source it did not come from.

| # | Title | Purpose | Ch. | Status |
|---|---|---|---|---|
| 1.1 | The digital health ecosystem under study | Situate DHIS2, FHIR, OCL and the counselling programme as coexisting systems | 1 | To draw |
| 1.2 | Loss of security properties at the agent boundary | Show the four properties (authorisation, minimisation, agency bounding, audit) and where each is lost | 1 | To draw |
| 2.1 | MCP architecture: host, client, server, transport | Establish protocol vocabulary. *Adapted from the MCP specification; adaptation stated in caption* | 2 | To draw |
| 2.2 | SMART on FHIR authorisation flow as comparator | Establish the nearest existing solution. *Adapted from SMART App Launch IG* | 2 | To draw |
| 3.1 | Research design: DSRM phases mapped to chapters | Show the process model instantiation | 3 | To draw |
| 3.2 | Baseline–treatment evaluation design (v0 vs v1) | Show the comparative logic and the frozen-suite sequencing | 3 | To draw |
| 4.1 | System actors and trust relationships | Identify every principal and what each is trusted for | 4 | To draw |
| 4.2 | Threat model: STRIDE adapted to the agent boundary | Map threat classes to components | 4 | To draw |
| 4.3 | Tool risk tiers over the implemented surface | Show T0–T3 partition of the sixty-one tools | 4 | To draw |
| 5.1 | Proposed reference architecture | Principal technical contribution | 5 | Drafted in text |
| 5.2 | Trust boundaries and data flows | Show the three boundaries and what crosses each | 5 | Drafted in text |
| 5.3 | Authentication and identity propagation flow | Sequence diagram: user → agent → MCP → backend | 5 | To draw |
| 5.4 | Authorisation decision flow (PDP/PEP) | Sequence diagram of a policy decision | 5 | To draw |
| 5.5 | Response gate: minimisation and provenance tagging | The component omitted by comparable designs | 5 | To draw |
| 5.6 | Human approval flow for T3 operations | Show suspension, surfacing and assent capture | 5 | To draw |
| 5.7 | Audit record structure and capture points | Show what is recorded and where | 5 | To draw |
| 6.1 | Prototype component structure | Map architecture components to Python modules | 6 | To draw |
| 6.2 | Middleware interception point in FastMCP | Show how mediation is achieved without per-tool modification | 6 | To draw |
| 7.1 | Adversarial results: v0 vs v1 by threat class | Principal evaluation figure | 7 | [REQUIRES EXPERIMENT] |
| 7.2 | Added latency distribution by tool tier | Cost evidence | 7 | [REQUIRES EXPERIMENT] |
| 7.3 | Audit completeness: mediation layer vs backend-only | Evidence for accountability construct | 7 | [REQUIRES EXPERIMENT] |
| 8.1 | Positioning against existing approaches | Comparison with SMART on FHIR and conventional gateways | 8 | To draw |

---

## List of Tables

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
| 7.1 | Adversarial scenario catalogue | 7 | Structure complete; results pending |
| 7.2 | Security results: v0 vs v1 | 7 | [REQUIRES EXPERIMENT] |
| 7.3 | Latency by tool tier | 7 | [REQUIRES EXPERIMENT] |
| 7.4 | False-positive analysis | 7 | [REQUIRES EXPERIMENT] |
| 7.5 | Mediation coverage | 7 | [REQUIRES EXPERIMENT] |
| 7.6 | Audit completeness | 7 | [REQUIRES EXPERIMENT] |
| 8.1 | Research questions and the evidence answering them | 8 | Conditional |
| 8.2 | Comparison with existing approaches | 8 | Complete |
| 9.1 | Contributions and their durability | 9 | Complete |
| 9.2 | Limitations and their consequences for interpretation | 9 | Complete |
