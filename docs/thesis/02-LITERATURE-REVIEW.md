# Chapter 2 — Literature Review

> **CHAPTER STATUS: SUBSTANTIVE DRAFT (18 November 2026).**
> Written from a structured, documented search executed 18 November 2026 (Appendix A). Every source cited here was located and its bibliographic identity checked during that search. Items whose page numbers, venues or exact provisions still need checking against the full text carry `[VERIFY …]` in Chapter 10; items that could not be located carry `[SOURCE VERIFICATION REQUIRED]`. Preprints are identified as such wherever they carry an argument.

---

## 2.1 Review scope and search protocol

### 2.1.1 Objectives of the review

The review establishes: (a) the state of health-system interoperability practice and the client model it assumes; (b) the technical foundations of DHIS2, FHIR and terminology services relevant to agent mediation; (c) the Model Context Protocol (MCP) as specified, including its authorization provisions and their limits; (d) the security research on MCP and tool-using agents, including runtime enforcement; (e) the security and governance frameworks applicable to agentic access; (f) the normative instruments governing health data in Nepal and in comparative jurisdictions; and (g) the boundary between (a) and (d), where the gap is located.

### 2.1.2 Review design and search protocol

The review is a **structured narrative review** with a documented, reproducible search, not a systematic review. The distinction is stated because Chapter 3 originally planned a PRISMA 2020 systematic review (Page et al., 2021). That design was revised for two reasons. First, the literature most decisive for the gap — MCP security and agent runtime enforcement — is less than two years old and is published overwhelmingly as preprints and specifications, for which database-indexed screening counts would be misleadingly small. Second, the thesis needs the review to *locate* the gap and test whether it survives, which a targeted, critical review does adequately; it does not need to estimate an effect across studies.

| Element | Specification |
|---|---|
| **Sources searched** | Web-indexed scholarly sources (arXiv, PubMed Central, publisher pages, DOAJ, ACM), specification publishers (modelcontextprotocol.io, hl7.org, genai.owasp.org, NIST), and Nepal government portals. Institutional databases (Scopus, Web of Science) were not available to this search; see limitations below |
| **Date of execution** | 18 November 2026 |
| **Date range** | 2015–2026 for interoperability and health cybersecurity; **2022–2026 for MCP, agentic AI and LLM security** |
| **Search blocks** | (B1) MCP security and measurement; (B2) prompt injection and agent defenses; (B3) runtime policy enforcement and authorization for agents; (B4) LLM agents in clinical and EHR settings; (B5) DHIS2 and FHIR implementation literature, including Nepal; (B6) health-sector cybersecurity and insider access; (B7) standards and legal instruments. Query strings are recorded verbatim in Appendix A |
| **Ordering** | B1 and B3 were executed first, because they determine whether the gap holds (risk R-02) |
| **Inclusion** | Addresses one of objectives (a)–(g); identifiable author, date and stable identifier (DOI, arXiv id, or versioned specification URL) |
| **Extraction** | For each source: problem addressed, client model assumed, controls proposed, evaluation method, evidence strength (peer-reviewed / preprint / specification / grey), and relevance to the gap |
| **Re-execution** | B1 and B3 to be re-run immediately before submission, since both fields publish weekly |

**Limitations of the search.** Without Scopus or Web of Science, coverage of the peer-reviewed health-informatics literature (B5, B6) is likely incomplete, and the review cannot claim saturation. The MCP and agent-security literature (B1–B3) is mostly preprints (§2.1.3). Both limitations are carried forward to §8.6.

### 2.1.3 Inclusion of grey literature and preprints

The review admits non-peer-reviewed sources under stated criteria, because in this field the authoritative sources are frequently not peer-reviewed. Protocol specifications, standards and national legal instruments *are* the primary sources for what a protocol requires or what a law provides; a peer-reviewed paper describing them is secondary. Specifications are admitted where the source is (i) the authoritative publisher of the artifact described (HL7 for FHIR; the MCP maintainers for MCP; NIST for NIST frameworks; the Nepal Law Commission for Nepali statute), (ii) publicly retrievable and version-identifiable, and (iii) cited for what it specifies rather than for empirical claims.

**Preprints** (arXiv) are admitted for MCP and agent security, where they are the primary research record. They are labeled as preprints at first citation, their empirical claims are reported as the authors' own measurements, and no argument in this thesis rests on a single preprint.

Vendor marketing material, undated blog posts and non-attributable secondary summaries are excluded. One exception is made for the *origin of a term*: *prompt injection* was named by Willison (2022) in a dated blog post and studied empirically shortly afterwards by Perez and Ribeiro (2022) and, for the indirect form, by Greshake et al. (2023). The blog post is cited only for the naming, and its grey-literature status is stated here.

---

## 2.2 Digital health interoperability

### 2.2.1 The interoperability problem and its levels

Lehne et al. (2019) frame interoperability as a precondition for digital medicine and distinguish four levels: **technical** (moving bytes between systems), **syntactic** (shared structure and format), **semantic** (shared meaning, carried by terminologies and ontologies) and **organizational** (shared processes, policies and governance across institutions). They note that published definitions draw these boundaries slightly differently; the four-level framing is adopted here as the most widely used.

The levels expose a dimension the literature leaves implicit. Semantic interoperability is the concern of the terminology layer, and the reason the studied implementation includes an OCL connector. But the property this thesis is concerned with — whether the *permissions and accountability* attached to data in one system survive when the data are reached through another — belongs to the organizational level. This thesis calls it **authority interoperability**. It is treated in the literature mainly through federated identity and consent management, and, as §2.4 and §2.8 show, only recently and partially in the context of agent mediation.

### 2.2.2 DHIS2

DHIS2 is an open-source health management information system platform used as a national HMIS in many low- and middle-income countries. **[SOURCE VERIFICATION REQUIRED — the current national-deployment figure must be cited from DHIS2's own dated documentation; the round number in general circulation is not used.]**

The implementation literature is substantial and consistently identifies the same strengths and the same weaknesses. Dehnavieh et al. (2019) synthesized 20 studies from 11 countries and grouped DHIS2's strengths into data management and economic themes, and its operational challenges into eleven themes including funding, communication infrastructure, training and **data security**. Byrne and Sæbø (2022), in a scoping review of more than 500 documents, found that DHIS2 data are used for decision-making but that the published record describes that use in little detail, and observed a recurring tension between centralized and decentralized access to data.

**Nepal.** The Ministry of Health and Population (MoHP) adopted DHIS2 as the national HMIS platform in 2016. Recent provincial studies report the same pattern as the international literature: in Gandaki Province, health professionals described DHIS2 as supporting evidence-based decisions while parallel reporting systems increased workload and threatened data quality (Bhatt et al., 2024); a desk review of 2021/22 data from 1,047 facilities in Lumbini Province documented persistent incompleteness and inconsistency in routine maternal, newborn and child health data (PLOS ONE, 2024 **[VERIFY author list]**). These studies concern data quality and use, not access governance; none examines how DHIS2's access model behaves when data are reached through an intermediary.

The architectural features relevant to this research are:

- **The Web API** — a REST interface covering metadata, data values, analytics and tracker domains; the surface the studied implementation consumes.
- **The metadata model** — data elements, indicators, datasets, programs and the organizational-unit hierarchy, addressed by opaque UIDs. The implementation's name-to-UID resolution has security consequences examined in §4.4.
- **The organizational-unit hierarchy** — the principal scoping mechanism: a user's data access is bounded by assigned organizational units. **This is the property that agent mediation through a shared service account collapses**, and its preservation is a core requirement (§4.5). The evaluation reproduces the collapse directly: without the governance layer, a provincial data manager's `USER_ORGUNIT` query resolves against the service account and returns the national total (§7.4).
- **Sharing and authorities** — per-object sharing with user and user-group granularity, plus role-based authorities; bypassed entirely by a superuser service credential.
- **Tracker** — individual-level data (tracked entities, enrollments, program stages, events).
- **Analytics** — the pre-aggregated query surface, which places analytics tools in tier T1 (§4.8).

### 2.2.3 HL7 FHIR

FHIR is HL7's current interoperability standard, organized around modular *resources* accessed through a RESTful API. Release 5 (version 5.0.0, published March 2023) is the release this thesis builds against (HL7 International, 2023a). Ayaz et al. (2021), reviewing 80 studies, found FHIR adopted across clinical data exchange, mobile health and research, with open challenges in data migration, implementation models and security.

Features relevant here:

- **Resources and search** — typed resources with defined search parameters; `Patient`, `Observation`, `Encounter`, `Condition`, `Consent`, `Provenance` and `AuditEvent` are directly relevant.
- **Bundles and pagination** — search returns bundles with continuation links; a client that follows them creates an unbounded-retrieval risk (§4.4).
- **Operations** — notably `Patient/$everything`, which returns a patient's complete compartment: the clearest instance of the disclosure problem in §1.4.3.
- **Security resources** — FHIR does not define an authorization model; it delegates to external frameworks. It provides `AuditEvent` for audit and `Consent` for patient permissions, including purpose-of-use and actor provisions. Consent is *represented* by the standard but *enforced* only if some component chooses to evaluate it — which is what the governance layer does (§5.5, §6.6).
- **SMART App Launch** — the dominant delegated-authorization framework for FHIR applications, providing OAuth 2.0-based scoped access with patient, user and system scope contexts (HL7 International, 2023b, version 2.2.0). **It is the nearest existing solution to the problem this thesis addresses and the principal comparator (§2.5.4, §8.4).**

### 2.2.4 Terminology services

Semantic comparability requires shared terminology: international code systems (SNOMED CT, ICD-11, LOINC), national and local dictionaries, and mappings between them. Open Concept Lab (OCL) is an open-source terminology management platform; Nepal operates a national OCL instance publishing international terminologies alongside national dictionaries. **[SOURCE VERIFICATION REQUIRED — cite the OCL API documentation version and the Nepal OCL instance URL with access date.]**

Terminology occupies an unusual position in this thesis. It is the **least** sensitive data in the system — public, read-only, without personal information — and so the lowest authorization priority. But it is a plausible **injection vector**: concept descriptions are free text retrieved into an agent's context, and a maliciously authored description is a route by which instructions could enter (Greshake et al., 2023). The architecture therefore places terminology in tier T0 for authorization while subjecting it to the same provenance and taint handling as clinical data (§5.7).

### 2.2.5 National interoperability policy in Nepal

The MoHP's National e-Health Strategy (Ministry of Health and Population, 2017) identifies the absence of standards and uniform codes as the reason most national systems lack functional linkages, and places *standards and interoperability* together with *legislation, policy and compliance* under its governance pillar. It does not address access by automated or AI intermediaries — unsurprisingly for a 2017 document — and **[REQUIRES MY DATA — confirm whether MoHP has issued later digital-health or health-data governance guidance (e.g., a national FHIR implementation guide or data-exchange directive) and cite it]**.

### 2.2.6 Interoperability approaches compared

**Table 2.1 — Interoperability approaches and their assumed client model**

| Approach | Client model assumed | Authorization | Audit | Suits agent mediation? |
|---|---|---|---|---|
| Direct API integration | Fixed application | Backend-enforced, per service account | Backend | No — collapses per-user authority |
| Interoperability mediator (OpenHIE-style) | Fixed application | Channel-level | Mediator + backend | Partially — no per-tool or per-task granularity **[VERIFY against OpenHIM documentation]** |
| SMART on FHIR | Registered, reviewed application | Delegated per-user, scoped | Backend `AuditEvent` | **Closest existing** — but presumes fixed client behavior and a single FHIR backend |
| Conventional API gateway | Fixed application | Policy at gateway | Gateway | Partially — no response-side minimization, no injection model |
| **MCP 2025-11-25 (as specified)** | Any conformant client | OAuth 2.1 at the transport, optional; stdio unspecified | Not specified | **No** (§2.3.2) |
| Generic MCP/agent runtime enforcement (§2.4.4) | Non-deterministic agent | Per tool call, rule-based | Hash-chained log (some) | Partially — domain-neutral; no patient, organizational-unit or consent semantics |
| **Proposed layer (Ch. 5)** | Non-deterministic agent | Per user, per tool, per patient, per purpose, consent-aware | Mediation-layer, per-patient reconstructible | Designed for it |

---

## 2.3 Model Context Protocol

### 2.3.1 Architecture and primitives

This thesis builds against the **MCP specification revision 2025-11-25** (Model Context Protocol, 2025), which is the revision implemented by the pinned SDK (`mcp` 1.29.0, `LATEST_PROTOCOL_VERSION = "2025-11-25"`). A later revision, **2026-07-28** (Model Context Protocol, 2026), was published after the artifact was built; its consequences are discussed in §2.3.4.

MCP defines a client–server architecture in which a *host* application instantiates *clients*, each connected to a *server*. Servers expose three primitives:

- **Tools** — model-invocable operations with declared input schemas. The unit of action, and the unit at which this thesis places authorization.
- **Resources** — retrievable context addressed by URI, selected by the application rather than invoked by the model.
- **Prompts** — reusable, parameterized templates selected by the user.

The studied implementation, at the evaluated revision (`v1-governance`), registers 63 tools, 5 resources (4 static and 1 template) and 7 prompts, over both stdio and streamable-HTTP transports. The transport distinction is security-relevant: a local stdio server inherits the desktop user's context, whereas a remote HTTP server is a network-reachable service requiring its own authentication.

### 2.3.2 Authorization provisions and their limits

In the 2025-11-25 revision, authorization is **optional**, applies to HTTP-based transports, and follows the OAuth 2.1 resource-server pattern: the MCP server validates access tokens issued for it and must not pass a client's token through to upstream services. Implementations using stdio are directed not to follow the authorization specification and instead to obtain credentials from the environment.

These provisions address **who may connect to a server and with what token**. They do not address:

1. whether a *particular acting human* may invoke a *particular tool* on a *particular record*;
2. how much data a tool response should contain relative to the task;
3. whether content returned by a tool may influence subsequent agent behavior;
4. what record of the interaction must be retained.

Errico et al. (2025, preprint) reach the same reading: the protocol specifies communication mechanisms but does not itself enforce authentication, authorization or access-control policy, and they recommend a gateway acting as a single enforcement point. Items (1)–(4) are the subject of Chapters 5–7, and the extent to which each can be enforced within the specification is RQ3.

### 2.3.3 Ecosystem and its security posture

The claim in §1.10 that MCP servers are "being built now, largely without these controls" can now be stated as a finding of other researchers rather than as an assertion:

- **Authentication is frequently absent.** Zhou et al. (2026, preprint) identified 7,973 live remote MCP servers and found that 40.55% exposed tools without any authentication; every one of the 119 OAuth-enabled servers they could test had at least one flaw.
- **Authorization is frequently not bound to the caller.** Huang et al. (2026, preprint) measured 6,137 servers and found 46.4% exhibiting *caller identity confusion*: authorization missing, cached or reused across callers, so that one authorization decision implicitly grants access to other, potentially untrusted callers. They also report that many servers do not enforce authorization at the level of the individual tool. This is precisely the failure mode of the studied baseline, in which every invocation runs under one service account (§4.4).
- **Server code carries MCP-specific vulnerabilities.** A static analysis of 1,899 open-source servers found general vulnerabilities in about 7.2% and MCP-specific tool poisoning in 5.5% (Hasan et al., 2025, preprint **[VERIFY author list]**).
- **Agents can be steered into harmful tool use.** Radosevich and Halloran (2025, preprint) showed that leading models can be induced through MCP tools to execute malicious code, establish remote access and steal credentials.
- **Taxonomies.** Hou et al. (2025, preprint) organize threats across the MCP server lifecycle and attacker types; Gaire et al. (2025, preprint) argue that in MCP the conventional separation of security from safety breaks down, because an epistemic error by the model and an unauthorized action can be indistinguishable in effect.

No measurement study located by this search examines health-data MCP servers specifically. **A structured survey of published health MCP servers remains a recommended addition** (§9.6); it requires no ethics approval.

### 2.3.4 The 2026-07-28 revision

The 2026-07-28 revision changes the protocol in three ways that bear directly on this thesis (Model Context Protocol, 2026):

1. **Statelessness.** The protocol moves from a stateful, session-based design to stateless request/response. The governance layer's injection defense keys *taint* to the session (§5.7, §6.6); under the new revision, the unit that carries taint must be redefined (for example, to a conversation or task identifier supplied by the host). This is recorded in the specification-limitation register as a forward-compatibility finding.
2. **Routable method and tool names.** Streamable-HTTP requests must carry `Mcp-Method` and `Mcp-Name` headers, which the maintainers describe as allowing gateways to route and authorize on headers. This makes an external, per-tool enforcement point easier to build without the private-SDK interception the prototype relies on (SL-01).
3. **Tighter token rules.** Clients must send RFC 8707 resource indicators; servers must accept only tokens issued for them and must not pass tokens through; confused-deputy risks for proxy servers are named explicitly; scope challenges may be computed per operation from the request's arguments.

None of these provisions supplies patient-level scope, task-bounded disclosure, consent evaluation or a retention obligation. The gap in items (1)–(4) of §2.3.2 therefore persists across both revisions, while the mechanics available for closing it improve.

---

## 2.4 AI agents, tool use and their security

### 2.4.1 Language models in clinical settings

Large language models encode substantial clinical knowledge: Singhal et al. (2023) reported 67.6% accuracy on US licensing-style questions for Flan-PaLM, while human evaluation exposed gaps that left Med-PaLM short of clinicians. Thirunavukarasu et al. (2023) review deployments that are "impressive but mixed" and identify accuracy, bias and accountability as unresolved.

This literature evaluates **models** — their answers, their errors, their calibration. The access architecture around the model is assumed. That observation is load-bearing for the gap: a model that answers correctly can still be given data it should not see, and nothing in a model-level evaluation detects that.

### 2.4.2 Tool-using agents in EHR settings

The shift from generating text to acting is recent and well documented. ReAct interleaves reasoning traces with actions against external environments (Yao et al., 2023), and Toolformer showed that models can learn to call external APIs themselves (Schick et al., 2023). In health, MedAgentBench placed agents in a FHIR-compliant virtual EHR with 300 physician-written tasks over 100 patient profiles and found them "not yet ready to serve as highly reliable agents", with retrieval easier than actions that write or modify (Jiang et al., 2025). LLM on FHIR let patients query their own FHIR records through a model and identified the need for precise filtering of health data as a challenge (Schmiedmayer et al., 2024, preprint).

The pattern across this work is that the agent is given an endpoint and evaluated on whether it completes the task. **Who the agent acts for, what it is permitted to see, and what it leaves behind are outside the evaluation.** Where MCP is used in health — for example Shehab's (2025, preprint) privacy-oriented multilingual health agent framework — privacy is addressed through data handling within the application rather than through authorization bound to the acting clinician and the patient record. **[VERIFY: confirm from the full text which privacy controls Shehab implements and whether they are evaluated.]**

### 2.4.3 Prompt injection

Prompt injection — input that causes a model to abandon its instructions — was named by Willison (2022) and demonstrated systematically through goal-hijacking and prompt-leaking attacks by Perez and Ribeiro (2022). Greshake et al. (2023) introduced **indirect** prompt injection, in which the attacker never addresses the model: instructions are planted in content an application later retrieves. Their central observation, that LLM-integrated applications "blur the line between data and instructions", is the threat this thesis's response gate and taint rule address.

Benchmarks have followed. InjecAgent assembled 1,054 test cases across 17 user tools and 62 attacker tools for single-step tool-integrated agents (Zhan et al., 2024); AgentDojo provides a stateful, extensible environment for multi-step tasks and found that existing attacks break some security properties but not all (Debenedetti et al., 2024). These benchmarks evaluate model-and-defense combinations in general-purpose domains (email, banking, travel); none involves health records, patient scope or consent.

Two conclusions follow for this thesis. First, defenses that rely on the model recognizing an injection are probabilistic; Errico et al. (2025) and Debenedetti et al. (2025) both argue for controls outside the model. Second, the evaluation in Chapter 7 deliberately uses a scripted agent, so it measures the *enforcement layer's* response to an injected instruction reaching it, not a model's susceptibility. That deviation is declared in §3.4 and §8.6.

### 2.4.4 Runtime enforcement for agents

The closest adjacent work is a fast-growing body of research on enforcing policy *outside* the model, at the boundary where the agent acts. It is the body of work that most directly tests whether this thesis's gap survives.

- **Control-flow and data-flow separation.** CaMeL extracts the control flow from the trusted user query, so that retrieved data cannot change which tools are called, and tracks provenance through capability metadata enforced by a custom interpreter; on AgentDojo it completed 77% of tasks with provable security against 84% undefended (Debenedetti et al., 2025, preprint).
- **Programmable privilege control.** Progent restricts agents to the tool calls a task requires using a JSON-Schema-based policy language, reducing attack success on the Agent Security Bench from 70.3% to 7.3% with automatically generated policies and to 0% with manual policies (Shi et al., 2025, preprint).
- **Rule-based runtime constraints.** AgentSpec specifies constraints as trigger–predicate–enforcement rules over agent actions, with millisecond overheads (Wang, Poskitt & Sun, 2026 **[VERIFY venue]**).
- **Enforcement at the MCP tool-call boundary.** Wang, Zhu and Li (2026), in the peer-reviewed journal *Electronics*, place a policy enforcement point at the MCP tool-call boundary, with declarative rules over a cross-step information-flow label system (source integrity, data sensitivity) and a synchronous SHA-256 hash-chained audit log, reporting a sub-millisecond overhead over a real stdio transport.
- **Authorization models for delegation.** Ibrahim and Li (2026, preprint) argue that existing identity and access management lacks executable primitives for recursive delegation and dynamic scope, and propose a compositional overlay on relationship-based access control.

**This literature substantially narrows the gap as originally stated.** A policy enforcement point at the tool-call boundary, information-flow (taint) labeling of retrieved content, and a hash-chained audit log have each been proposed and evaluated before or alongside this thesis, and these mechanisms cannot be claimed as novel here. What the located work does **not** contain is:

1. **Domain-bound authorization** — binding each call to the authenticated *acting human* and to their *organizational-unit and patient scope* across heterogeneous backends, rather than to a tool allow-list;
2. **Consent as an enforcement input** — evaluating FHIR `Consent` before and after the call, with a break-glass path that requires human approval;
3. **Task-bounded disclosure** — response-side minimization by declared purpose, rather than only call-side blocking;
4. **Per-patient accountability** — an audit that lets a data subject's access history be reconstructed (PR-04), not only one that is tamper-evident;
5. **Evaluation against a real baseline in a health setting** — a v0/v1 comparison on a working DHIS2 + FHIR + terminology server, with the false-positive cost on legitimate clinical and program workloads measured rather than assumed.

The general-purpose systems are evaluated on general-purpose benchmarks; the health-agent systems are evaluated on task completion. The intersection is where the contribution now sits (§2.8.2).

### 2.4.5 The boundary this thesis maintains

Throughout, this research distinguishes **AI-generated information** from **clinical decision-making or autonomous clinical action**. The prototype produces the former. No claim of clinical safety, decision support or diagnostic capability is made anywhere in this thesis, and a prototype functioning technically is not evidence of clinical safety. This boundary is a stated requirement (§4.6) rather than a disclaimer appended after the fact.

---

## 2.5 Security frameworks

Four frameworks are used analytically. The selection is deliberately constrained: an initial framing considered fourteen candidate frameworks, reduced on the grounds that breadth of framework citation is not evidence of rigor.

### 2.5.1 NIST AI Risk Management Framework

NIST AI 100-1 (National Institute of Standards and Technology, 2023) organizes AI risk management into four functions — GOVERN, MAP, MEASURE and MANAGE. It is used here as the organizing structure for AI-specific risk: GOVERN maps to policy definition, MAP to the threat register (Ch. 4), MEASURE to the evaluation design (Ch. 7), and MANAGE to the enforcement and approval components (Ch. 5).

### 2.5.2 OWASP Top 10 for LLM Applications

The OWASP list is the most widely used threat taxonomy specific to LLM applications. This thesis uses the **2025 edition** (OWASP Foundation, 2024), whose entries include LLM01:2025 Prompt Injection, LLM02:2025 Sensitive Information Disclosure and LLM06:2025 Excessive Agency — the last defined through excessive functionality, permissions and autonomy, and mitigated by limiting tools and permissions to the minimum necessary. A 2026 edition was published in August 2026, informed for the first time by real-world incidents; prompt injection and sensitive information disclosure keep the first two positions, and excessive agency rises to third. The threat register (§4.7) cites only LLM01, whose meaning is unchanged between editions. **[VERIFY: confirm the 2025 edition's publication date and the 2026 edition's numbering from genai.owasp.org before final submission.]**

### 2.5.3 Zero Trust Architecture (NIST SP 800-207)

Rose et al. (2020) specify zero trust as an architecture that removes implicit trust and evaluates every access request individually, separating a policy decision point (PDP) from a policy enforcement point (PEP). This is the named justification for the central design decision in Chapter 5.

It also frames the thesis's principal analytical extension. Zero trust presumes a subject whose identity and attributes can be established and whose intent, once authorized, is stable for the duration of a request. An agent's intent is not stable: it can be rewritten by the data returned by the very request being authorized (Greshake et al., 2023). §5.7 argues that this is why response-side control and taint propagation are architecturally necessary — an extension of zero trust, consistent with the information-flow approaches of §2.4.4, rather than a simple application of it.

### 2.5.4 SMART on FHIR as comparator

SMART App Launch 2.2.0 is treated as the nearest existing solution rather than as background. It provides delegated, OAuth-based access with patient-, user- and system-level scopes and a launch context that can fix the patient in view. The comparison in §8.4 must answer directly why it is not sufficient. The answer this review supports, to be confirmed clause by clause against the IG text:

- SMART authorizes a **registered application** whose behavior is reviewed at registration; an agent's sequence of calls is chosen at run time and can be redirected by retrieved content.
- Scopes are **resource-type-granular**; they do not express task or purpose.
- SMART addresses **FHIR only**; the studied setting also includes DHIS2, whose organizational-unit model has no SMART equivalent.
- It contains **no response-side minimization** and **no model of instruction-bearing data**.

The 2026-07-28 MCP revision's per-operation scope challenges (§2.3.4) move MCP closer to SMART's model, but neither supplies the four properties above.

### 2.5.5 Frameworks considered and set aside

NIST CSF 2.0, NIST SSDF (SP 800-218), ISO/IEC 27001, ISO/IEC 27701, ISO/IEC 42001 and ISO/IEC 23894 were each considered. SSDF is cited once in §5.9 for secure development practice. ISO/IEC 42001 and 23894 are cited in §2.6 as the standards-track counterparts to the NIST AI RMF. The remainder are not used analytically, because citing a framework without applying it is decorative.

**CISA** (the US Cybersecurity and Infrastructure Security Agency) publishes relevant guidance — Secure by Design and the Zero Trust Maturity Model — but is a government agency rather than a standards body. Where used, specific named documents are cited; "CISA" is not cited as a framework, and the collision with ISACA's *Certified Information Systems Auditor* credential is noted.

**AAISM**, ISACA's AI security management credential, was considered and is not used analytically. A professional certification's body of knowledge is frequently paywalled, which prevents an examiner from verifying it, and the relevant content is available from the NIST AI RMF and ISO/IEC 42001 as primary sources. **[SOURCE VERIFICATION REQUIRED — confirm the credential's exact title and launch year from isaca.org if it is mentioned at all; otherwise delete this paragraph.]**

---

## 2.6 Normative and legal instruments

**Table 2.3 — Normative instruments and their applicability**

| Instrument | Status in this study | Applicability |
|---|---|---|
| **Individual Privacy Act, 2075 (2018)** (Nepal) | **Primary** — the law of the jurisdiction in which the studied systems operate and the data subjects reside | Directly applicable. Secondary summaries consistently describe health and physical or mental condition as sensitive personal information, restrict its processing to purposes such as diagnosis, treatment and emergency, and require consent for disclosure. **[SOURCE VERIFICATION REQUIRED — these provisions must be read and cited section by section from the official Nepal Law Commission text; secondary summaries disagree on section numbers.]** |
| **Electronic Transactions Act, 2063 (2008)** (Nepal) | Primary | Governs electronic records and unauthorized access to computer systems. **[SOURCE VERIFICATION REQUIRED — official text]** |
| **National e-Health Strategy 2017** (MoHP) | Primary policy | Standards and interoperability as a governance pillar (§2.2.5) |
| **GDPR** (Regulation (EU) 2016/679) | Comparative reference; requirement source | Limited — engaged only via EU-resident data subjects (diaspora users, UC-22) |
| **HIPAA Security Rule** (45 CFR Part 164, Subpart C) | Comparative reference; requirement source | Does not apply in Nepal; used as a well-specified reference model for technical safeguards, including audit controls |
| ISO/IEC 42001:2023; ISO/IEC 23894:2023 | Standards-track counterparts to the NIST AI RMF | Voluntary; cited for AI management and risk vocabulary |

**Methodological position, stated once and adhered to throughout:** these instruments are used as **sources of design requirements**. The thesis does not assert compliance with, or certification under, any of them. Compliance is a determination made by a regulator or auditor about a deployed system in an organizational context, not a property a thesis can confer on an architecture.

Anchoring the normative analysis in Nepali law rather than in the more commonly cited American and European instruments is deliberate. The data subjects are Nepali, the systems run on Nepali infrastructure, and the ministry is a stakeholder. A privacy analysis that examined HIPAA and GDPR while omitting the law that actually governs the data would be a visible weakness. Notably, the consent and purpose provisions summarized above map directly onto requirements PR-01 (purpose limitation) and PR-03 (consent honored, override only with recorded justification), which is why consent enforcement was added to the artifact (§6.6).

---

## 2.7 Health-sector cybersecurity

The health-cybersecurity literature is organized around the hospital as an institution under attack. Argaw et al. (2020) recommend a risk-based approach — identifying at-risk IT assets, weighing risks and benefits, and investing in end-user training, patch management and information sharing — and treat medical devices and privacy-conscious data sharing as distinct problems. **[REQUIRES STAGE 3 — add one or two LMIC-specific sources on health-system cybersecurity capacity; the institutional-database search should target these.]**

More directly relevant is the work on **inappropriate access by authorized insiders**, because agent-mediated access is structurally closer to an insider-access problem than to a perimeter problem: the agent holds valid credentials and the question is whether each use of them is appropriate. That literature relies on audit logs. Boxwala et al. (2011) applied statistical and machine-learning methods to EHR access logs to flag suspicious access, noting that conventional audit relies on simple patterns such as VIP records; an AMIA evaluation of rule-based auditing found that the volume of accesses in large organizations makes manual review infeasible (**[VERIFY authors and citation for PMC5977720]**).

Two points carry forward. First, this literature presumes human or fixed-application actors; it predates agentic access as a threat surface. Second, it shows that audit is only useful when the record identifies **who acted, on which patient, and why** — the properties a shared service account destroys and that requirement PR-04 restores.

---

## 2.8 Synthesis and research gap

### 2.8.1 Gap analysis

**Table 2.2 — Literature gap analysis**

| Body of work | What it establishes | What it does not address | This research |
|---|---|---|---|
| DHIS2 and FHIR implementation (Dehnavieh et al., 2019; Byrne & Sæbø, 2022; Ayaz et al., 2021; Bhatt et al., 2024) | Adoption, data use, data quality, implementation challenges, including in Nepal | Access governance when data are reached through an intermediary | Preserves organizational-unit and patient scope through an agent intermediary |
| SMART App Launch 2.2.0 | Delegated, scoped, per-user authorization to a registered application | Run-time-chosen behavior; task/purpose granularity; non-FHIR backends; response-side control | Adapts scope delegation to a caller whose behavior cannot be fixed in advance |
| MCP 2025-11-25 and 2026-07-28 | Transport-level OAuth 2.1; audience binding; no token passthrough; (2026) routable tool names | Patient-level scope, purpose-bounded disclosure, consent, retention obligation | Adds these above transport authentication; records where the specification constrains enforcement |
| MCP measurement studies (Zhou et al., 2026; Huang et al., 2026; Hasan et al., 2025) | Widespread missing authentication and caller-identity confusion | Remedies evaluated in a regulated domain | Demonstrates and measures a remedy in health |
| Agent runtime enforcement (Debenedetti et al., 2025; Shi et al., 2025; Wang et al., 2026; Wang, Zhu & Li, 2026) | Tool-call PEPs, information-flow labels, privilege policies, hash-chained audit | Patient/organizational-unit scope, consent, purpose minimization, per-patient accountability; health workloads and false-positive cost | Instantiates these mechanisms with health semantics and evaluates them against a real baseline |
| Prompt-injection research (Greshake et al., 2023; Zhan et al., 2024; Debenedetti et al., 2024) | Indirect injection; benchmarks for general-purpose agents | Health records as an injection vector; consequences under patient scope | Tests injection through DHIS2 free text and OCL descriptions |
| LLMs and agents in health (Singhal et al., 2023; Thirunavukarasu et al., 2023; Jiang et al., 2025) | Model capability; agent task completion on FHIR | The access architecture: whom the agent acts for, what it may see | Shifts the unit of analysis from model behavior to access architecture |
| Health cybersecurity and insider access (Argaw et al., 2020; Boxwala et al., 2011) | Institutional risk management; audit-based detection of inappropriate access | Agentic access as a threat surface | Adds the agent mediation boundary to the health threat model |
| Zero trust (Rose et al., 2020) | Per-request evaluation; PDP/PEP separation | Subjects whose intent is rewritten by their own inputs | Tests the decomposition where intent is rewritable |

### 2.8.2 Gap statement

> The reviewed literature addresses health-system interoperability for deterministic clients, and agent security through domain-neutral runtime enforcement evaluated on general-purpose benchmarks. Measurement studies show that deployed MCP servers commonly lack per-caller and per-tool authorization. The review located no work that binds an AI agent's tool calls to the authenticated acting clinician's organizational-unit and patient scope across heterogeneous health backends, evaluates patient consent as an enforcement input, bounds disclosure by declared purpose, and makes each patient's access history reconstructible — and none that evaluates such controls against a working, un-governed baseline with the false-positive cost on legitimate health workloads measured.

This is narrower than the gap stated in the research proposal. As anticipated in §3.9, the search found work that substantially addresses the *generic* mechanism — a tool-call enforcement point with taint labels and a hash-chained audit. The contribution is therefore repositioned onto the **health-specific authorization semantics**, the **empirical evaluation**, and the **specification-limitation findings**, all of which stand independently of the generic mechanism.

### 2.8.3 Positioning of the contribution

Following Gregor and Hevner's (2013) knowledge-contribution framework, this research is positioned as **exaptation**: known solutions — zero-trust policy decomposition, attribute-based authorization, information-flow labeling, data minimization and structured audit — extended to a problem domain in which their existing formulations do not straightforwardly apply.

The positioning is deliberately modest. It concedes that the constituent mechanisms are not novel, cites the work in which they appear (§2.4.4), and locates the contribution in the extension, the instantiation and the evidence. It also supplies the direct answer to the anticipated challenge that the artifact is "a gateway with a log" (§12, Q1):

> A conventional gateway authorizes a known client whose behavior is fixed, and a generic agent firewall decides whether a tool call is allowed. This layer decides whether *this clinician*, through an agent whose instructions can be rewritten by what it reads, may obtain *this patient's* data, for *this purpose*, given *this patient's recorded consent* — and leaves a record from which the patient's own access history can be reconstructed. Those semantics, not the interception point, are what make the response gate, the consent evaluation and the per-patient audit necessary rather than incremental.
