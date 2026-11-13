# Chapter 2 — Literature Review

> **CHAPTER STATUS: STRUCTURED SKELETON.**
> This chapter is written to the depth that verifiable primary sources support. Specifications, standards and framework documents are cited directly and are reliable. **Peer-reviewed empirical literature is not cited here, because it has not yet been systematically searched.** Every location requiring such evidence is marked. Populating them is Stage 3 (Phase 2 of the research design, §3.5) and is the single largest remaining writing task.
>
> This is a deliberate methodological choice, not an omission of convenience. Fabricating plausible-looking citations would be undetectable to a casual reader and fatal on examination.

---

## 2.1 Review scope and search protocol

### 2.1.1 Objectives of the review

The review establishes: (a) the state of health-system interoperability practice and the client model it assumes; (b) the technical foundations of DHIS2, FHIR and terminology services relevant to agent mediation; (c) the Model Context Protocol as specified, including its authorisation provisions and their limits; (d) the security and governance frameworks applicable to agentic access; (e) the normative instruments governing health data in the study jurisdiction and in comparative jurisdictions; and (f) the boundary between (a) and (d), where the gap is located.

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

The review admits non-peer-reviewed sources under stated criteria, because in this field the authoritative sources are frequently not peer-reviewed. Protocol specifications, standards, and national legal instruments *are* the primary sources for what a protocol requires or what a law provides; a peer-reviewed paper describing them is secondary. Admitted where the source is: (i) the authoritative publisher of the artefact described (HL7 for FHIR; the MCP maintainers for MCP; NIST for NIST frameworks; the Nepal Law Commission for Nepali statute); (ii) publicly retrievable and version-identifiable; and (iii) cited for what it specifies rather than for empirical claims.

**Vendor marketing material, undated blog posts and non-attributable secondary summaries are excluded.** Where an idea originates in grey literature but has entered general technical usage — the term *prompt injection* being the salient example — the review will trace and cite the original source, and will state its grey-literature status. **[SOURCE VERIFICATION REQUIRED — identify and verify the originating publication for the term "prompt injection" before citing it.]**

---

## 2.2 Digital health interoperability

### 2.2.1 The interoperability problem and its levels

**[REQUIRES STAGE 3 — establish the standard levels-of-interoperability framing (technical, syntactic, semantic, organisational) from a citable source rather than from general usage. Candidate sources include HIMSS and ISO definitions; verify current formulations and cite precisely.]**

The distinction that matters for this thesis is between **semantic** interoperability — the concern of the terminology layer, and the reason the studied implementation includes an OCL connector — and what might be called **authority** interoperability: whether the permissions and accountability structures of one system survive transmission to another. The literature treats the former extensively. The latter is treated primarily in the context of federated identity and consent management, and, this review argues, not at all in the context of agent mediation.

### 2.2.2 DHIS2

DHIS2 is an open-source health management information system platform, used as the national HMIS in a large number of countries. **[REQUIRES STAGE 3 — cite the current authoritative figure for national deployments from DHIS2's own documentation or a peer-reviewed source; do not use the round number in general circulation without verification.]**

Architecturally, the features relevant to this research are:

- **The Web API.** A comprehensive REST interface covering metadata, data values, analytics and tracker domains. This is the surface the studied implementation consumes.
- **Metadata model.** Data elements, indicators, datasets, programmes, category combinations, and the organisational-unit hierarchy. Identifiers are opaque UIDs, which is why the implementation includes name-to-UID resolution — a design decision with security consequences examined in §4.4.
- **The organisational-unit hierarchy.** The principal scoping mechanism. A user's data access is bounded by their assigned organisational units. **This is the property that agent mediation collapses**, and its preservation is a core requirement in §4.5.
- **Sharing and access control.** Per-object sharing settings with user and user-group granularity, plus role-based authorities. In the studied programme, sharing is configured to a named counsellor user group with public access set to none — an appropriately restrictive configuration that a superuser service credential entirely bypasses.
- **Tracker.** Tracked entity instances, enrolments, programme stages and events — the individual-level data model. The studied counselling programme uses five stages and 160 data elements over 19,699 enrolled entities.
- **Analytics.** Pre-aggregated query surface, returning aggregate values. Its aggregate nature is what places the analytics tools in the T1 risk tier in §4.8.
- **Audit.** DHIS2 maintains audit records; their granularity and the identity they record are examined in §7.6 as the comparator for the accountability-completeness construct.

**[REQUIRES STAGE 3 — peer-reviewed literature on DHIS2 implementation, data quality and interoperability, particularly in LMIC contexts. This body of work exists and is substantial; it must be reviewed properly rather than gestured at.]**

### 2.2.3 HL7 FHIR

FHIR is the current HL7 interoperability standard, structured around modular *resources* accessed through a RESTful API. Features relevant here:

- **Resources and the REST API.** Typed resources with defined search parameters; `Patient`, `Observation`, `Encounter`, `Condition`, `Immunization`, `Consent` and `Provenance` are directly relevant to the studied use cases.
- **Bundles and pagination.** Search returns bundles with continuation links; the implementation's client follows these, which creates an unbounded-retrieval risk addressed in §4.4.
- **Operations.** `$validate`, and notably `Patient/$everything`, which returns a patient's complete compartment. This single operation is the clearest instance of the disclosure problem in §1.4.3.
- **Profiles and implementation guides.** Constraint and extension mechanisms. The candidate's ecosystem includes a FHIR IG defining sixteen profiles, three CodeSystems including a tele-call consent system, and NamingSystems including one for counselling identifiers — the artefact that would permit cross-system identity resolution.
- **Security.** FHIR does not itself define an authorisation model, delegating to external frameworks. The `AuditEvent` resource provides an audit representation; the `Consent` resource represents patient permissions. **Both exist in the candidate's ecosystem and neither is enforced by any component** — a finding that motivates requirements in §4.6.
- **SMART on FHIR.** The dominant delegated-authorisation framework for FHIR applications, providing OAuth 2.0-based scoped access with defined scope syntax. **This is the nearest existing solution to the problem this thesis addresses and functions as its principal comparator (§8.4).**

**[SOURCE VERIFICATION REQUIRED — cite the specific FHIR release (R5) and the SMART App Launch IG version, both dated.]**

### 2.2.4 Terminology services

Semantic comparability requires shared terminology. The relevant infrastructure comprises international terminologies (SNOMED CT, ICD-11, LOINC), national and local dictionaries, and the mapping relationships between them. Open Concept Lab is an open-source terminology management platform; Nepal operates a national OCL instance publishing both international terminologies and national dictionaries.

For this thesis, terminology occupies an unusual position. It is the **least** sensitive data in the system — public, read-only, containing no personal information — and therefore the lowest governance priority. But it is a plausible **injection vector**: terminology concept descriptions are free text retrieved into an agent's context, and a compromised or maliciously authored concept description is a route by which instructions could enter. The architecture accordingly treats terminology as tier T0 for authorisation purposes while subjecting it to the same response-gate provenance tagging as clinical data (§5.7).

### 2.2.5 Interoperability approaches compared

**Table 2.1 — Interoperability approaches and their assumed client model**

| Approach | Client model assumed | Authorisation | Audit | Suits agent mediation? |
|---|---|---|---|---|
| Direct API integration | Fixed application | Backend-enforced, per service account | Backend | No — collapses per-user authority |
| Mediation engine (e.g. OpenHIM-class) | Fixed application | Channel-level | Mediator + backend | Partially — no per-tool or per-task granularity |
| SMART on FHIR | Registered, reviewed application | Delegated per-user, scoped | Backend `AuditEvent` | **Closest existing** — but presumes fixed client behaviour |
| Conventional API gateway | Fixed application | Policy at gateway | Gateway | Partially — no response-side minimisation, no injection model |
| **MCP (as specified)** | Any conformant client | Transport-level only | Not specified | **No — the gap this thesis addresses** |
| **Proposed layer (Ch. 5)** | Non-deterministic agent | Per-user, per-tool, per-task | Mediation-layer, semantically complete | Designed for it |

**[REQUIRES STAGE 3 — populate the mediation-engine row from primary documentation, and verify whether comparable agent-mediation work exists that should be added as a row.]**

---

## 2.3 Model Context Protocol

### 2.3.1 Architecture and primitives

**[SOURCE VERIFICATION REQUIRED — this section must be written from the current specification text at `modelcontextprotocol.io`, with the revision identifier and date recorded. The description below reflects the protocol's general structure and must be verified line by line before submission.]**

MCP defines a client–server architecture in which a *host* application instantiates *clients*, each maintaining a stateful session with a *server*. Servers expose three primitives:

- **Tools** — model-invocable operations with declared input schemas. The unit of action, and the unit at which this thesis proposes authorisation.
- **Resources** — retrievable context addressed by URI, application-controlled rather than model-invoked.
- **Prompts** — reusable, parameterised workflow templates, user-selected.

The studied implementation registers sixty-one tools, four resources and six prompts, and supports both stdio (local) and streamable-HTTP (remote) transports. The transport distinction is security-relevant: a local stdio server inherits the desktop user's context, whereas a remote HTTP server is a network-reachable service requiring its own authentication.

### 2.3.2 Authorisation provisions and their limits

**[SOURCE VERIFICATION REQUIRED — characterise the current authorisation specification precisely, from the specification.]**

The essential analytical point for this thesis, to be substantiated against the specification text: the protocol's authorisation provisions address **session establishment** — whether a client may connect to a server, and with what credentials. They do not address:

1. whether a *particular acting human* may invoke a *particular tool*;
2. how much data a tool response should contain relative to the task;
3. whether content returned by a tool may influence subsequent agent behaviour;
4. what record of the interaction must be retained.

Items (1)–(4) are the subject matter of Chapters 5–7, and the extent to which each can be enforced within the specification is precisely RQ3.

### 2.3.3 Ecosystem and its security posture

**[REQUIRES STAGE 3 — survey published MCP servers exposing health data and characterise their security posture systematically. A structured survey of public MCP health servers would be a genuinely valuable and readily executable addition, and would strengthen the claim in §1.10 that such servers are "being built now, largely without these controls" — which is currently an assertion rather than a finding.]**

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

NIST AI 100-1 (NIST, 2023) structures AI risk management around four functions: GOVERN, MAP, MEASURE and MANAGE. It is used here as the organising structure for AI-specific risk, and its functions map onto the artefact's layers: GOVERN to policy definition, MAP to the threat register (Ch. 4), MEASURE to the evaluation design (Ch. 7), and MANAGE to the enforcement and approval components (Ch. 5).

### 2.5.2 OWASP Top 10 for LLM Applications

The most widely adopted threat taxonomy specific to LLM applications, covering prompt injection, sensitive information disclosure, excessive agency and related classes. It is used as the threat taxonomy against which the register in §4.7 is mapped, ensuring the threat model is grounded externally rather than invented.

**[SOURCE VERIFICATION REQUIRED — the list has been revised since first publication. Cite the exact version and year used, and note that entry numbering differs between versions.]**

### 2.5.3 Zero Trust Architecture (NIST SP 800-207)

Rose, Borchert, Mitchell and Connelly (2020) specify zero trust as an architectural approach eliminating implicit trust and evaluating every access request individually, with an explicit separation between a policy decision point and a policy enforcement point.

This is the **named justification for the central design decision** in Chapter 5. It also frames the thesis's principal analytical extension: zero trust presumes a subject whose identity and attributes can be established and whose intent, once authenticated and authorised, is stable for the duration of a request. An agent's intent is not stable, because it can be rewritten by the data returned by the very request being authorised. §5.7 argues that this is why response-side control is architecturally necessary rather than optional — an extension of zero trust rather than an application of it.

### 2.5.4 SMART on FHIR as comparator

Treated as the nearest existing solution rather than as background. The comparison in §8.4 must answer directly: *if SMART on FHIR already provides delegated, scoped, per-user authorisation for FHIR, why is it not sufficient?* The anticipated answer, to be substantiated: SMART authorises a **registered application whose behaviour is fixed and reviewable**, scopes are resource-type-granular rather than task-granular, it addresses only FHIR and not the heterogeneous multi-backend case, and it contains no response-side minimisation and no model of instruction-bearing data. Each of these must be verified against the specification rather than assumed.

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

**Methodological position, stated once and adhered to throughout:** these instruments are used as **sources of design requirements**. The thesis does not assert compliance with, or certification under, any of them. Compliance is a determination made by a regulator or auditor about a deployed system in an organisational context, not a property a thesis can confer on an architecture.

The decision to anchor the normative analysis in Nepali law rather than in the more commonly cited American and European instruments is deliberate. The data subjects are Nepali; the systems run on Nepali infrastructure; the ministry is a stakeholder. A privacy analysis that examines HIPAA and GDPR while omitting the law that actually governs the data would be a visible weakness, and the alternative — designing against the applicable jurisdiction with HIPAA and GDPR as comparative reference models — is both more defensible and more original.

---

## 2.7 Health-sector cybersecurity

**[REQUIRES STAGE 3 — literature on healthcare cybersecurity: threat landscape, ransomware, insider threat, medical device security, and the specific challenges of low-resource settings. The analytical point to establish: this literature substantially predates agentic access as a threat surface, and its controls presume human or fixed-application actors.]**

Particular attention should be paid to work on **insider threat and inappropriate access to records**, since agent-mediated access is structurally closer to an insider-access problem than to a perimeter problem, and the audit and minimisation literature from that tradition is directly relevant.

---

## 2.8 Synthesis and research gap

### 2.8.1 Gap analysis

**Table 2.2 — Literature gap analysis** *(provisional pending §2.1.2 execution)*

| Body of work | What it establishes | What it does not address | This research |
|---|---|---|---|
| DHIS2–FHIR interoperability and mediation | System-to-system exchange, mediation, mapping, transformation | Presumes a deterministic client integrating against a fixed contract | Extends the mediation pattern to a non-deterministic agent caller |
| SMART on FHIR / SMART App Launch | Delegated user authorisation to a registered, reviewed application; scoped tokens | Client behaviour is fixed and inspectable; an agent's is neither; single-backend; no response-side control | Adapts scope delegation where client behaviour cannot be fixed in advance |
| MCP specification and its authorisation revisions | Transport-level authentication; OAuth 2.1 resource-server pattern | Per-tool authorisation, response minimisation, audit obligation, injection resistance | Adds a policy, minimisation and audit layer above transport authentication; documents where the specification constrains enforcement |
| OWASP LLM Top 10; NIST AI RMF; ISO/IEC 23894 | Names and structures the threat classes and risk functions | Domain- and technology-neutral; no reference architecture; no health-data instantiation | Instantiates the taxonomy against a concrete sixty-one-tool health surface with implemented, tested controls |
| LLMs in healthcare | Model capability, clinical accuracy, hallucination behaviour | Evaluates *models*; the access architecture is largely assumed | Shifts the unit of analysis from model behaviour to access architecture |
| Health-sector cybersecurity | Network, endpoint, ransomware, regulatory posture | Substantially predates agentic access as a threat surface | Adds the agent mediation boundary to the health threat model |
| Zero trust architecture | Per-request evaluation; PDP/PEP separation; no implicit trust | Formulated for subjects whose intent is stable once authorised | Applies and tests the decomposition where the subject's intent is rewritable by its own inputs |

### 2.8.2 Gap statement

> The reviewed literature addresses health-system interoperability for deterministic clients, and AI-security risk at the level of general frameworks and model-level behaviour. It indicates limited empirical work on the architectural boundary between the two: specifically, how per-user authorisation, task-bounded disclosure and semantically complete auditability from an existing health information system can be preserved when access is delegated to an autonomous agent, and limited comparative evaluation of such controls against a working implementation.

**[TO BE RESTATED after §2.1.2 is executed, in whatever form the evidence supports. If the search identifies work that substantially addresses this gap, the gap must be narrowed or the contribution repositioned — most plausibly onto the empirical evaluation and the specification-limitation findings, which stand independently. This possibility is anticipated in §3.9 and is not treated as a failure condition.]**

### 2.8.3 Positioning of the contribution

Following Gregor and Hevner's (2013) knowledge-contribution framework, this research is positioned as **exaptation**: known solutions — zero-trust policy decomposition, attribute-based authorisation, data minimisation, structured audit — extended to a new problem domain in which their existing formulations do not straightforwardly apply.

The positioning is deliberately modest. It concedes that the constituent mechanisms are not novel and locates the contribution in the extension, the instantiation and the evidence. It also supplies the direct answer to the anticipated challenge that the artefact is merely an API gateway with an audit log:

> A conventional gateway authorises a known client whose behaviour is fixed. This layer authorises a non-deterministic caller whose instructions can be rewritten by the data it retrieves. That difference is what makes the response gate, the structural separation of data from instruction, and the semantically complete audit record architecturally necessary rather than incremental.
