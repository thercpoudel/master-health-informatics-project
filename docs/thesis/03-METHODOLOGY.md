# Chapter 3 — Research Methodology

## 3.1 Research paradigm

This research is conducted within a **design science** paradigm. Its purpose is not to describe or explain an existing phenomenon but to construct an artefact that addresses an identified problem, and to evaluate whether and at what cost it does so.

The epistemological position is pragmatic: knowledge is generated through building and evaluating, and the artefact's behaviour under evaluation constitutes the evidence. This position carries a specific obligation, which this chapter discharges explicitly — because the researcher is also the builder, the evaluation must be designed to be capable of producing an unfavourable result, and must be constructed before the artefact it evaluates (§3.6.3).

## 3.2 Research design

The study follows the Design Science Research Methodology of Peffers, Tuunanen, Rothenberger and Chatterjee (2007), within the guidelines of Hevner, March, Park and Ram (2004). Contribution is positioned per Gregor and Hevner (2013). Evaluation is designed per Venable, Pries-Heje and Baskerville's (2016) FEDS framework. **[SOURCE VERIFICATION REQUIRED — confirm volume, issue and page numbers for all four references before submission.]**

### 3.2.1 Justification

DSR is selected rather than defaulted to, on four grounds.

1. **The output is an artefact addressing a field-observed problem.** This is DSR's definitional case rather than a stretched application.
2. **Hevner's relevance cycle is satisfied** by a documented operational problem in a real deployment, evidenced independently of this research in the candidate's prior use-case analysis and verifiable by source inspection of the implementation.
3. **The rigour cycle is satisfied** by grounding in named external frameworks — STRIDE (Shostack, 2014), OWASP Top 10 for LLM Applications, NIST AI RMF, NIST SP 800-207 — rather than in criteria invented for the study. This matters: a threat model constructed by the same person who builds the defence is circular unless its categories come from outside.
4. **DSR permits demonstration and evaluation without human subjects, randomisation or clinical outcome data**, none of which are obtainable in a master's timeframe.

### 3.2.2 Alternatives considered and rejected

An **experimental design** comparing agent behaviour across conditions would require a participant sample and control of model non-determinism that cannot be achieved at this scale; it would be underpowered and an examiner would correctly identify this. A **survey** of implementer practice would describe the problem without addressing it. A **case study** would document the deployment without producing the artefact. **Action research** would require organisational embedding and an intervention cycle incompatible with the ethics position in §3.8.

## 3.3 The artefact and the unit of analysis

The unit of analysis is the **mediation boundary** — the interface between an MCP client and the backend health systems — and not the model, the agent, or the health systems themselves.

This delimitation is load-bearing. It means the research makes no claim about model behaviour, clinical accuracy or health outcomes, and that findings are not invalidated by model improvement or degradation. What is claimed concerns the architecture around the model.

## 3.4 Baseline and treatment

The methodological core of this research, and the element that most distinguishes it from typical design-science studies.

### 3.4.1 A naturally occurring baseline

The candidate possesses a pre-existing, functioning artefact that lacks the property under investigation. This was established by source inspection rather than assumed:

- 61 registered tools across three connectors; 4 resources; 6 prompts.
- Present: environment-driven configuration, token and basic authentication to backends, connection pooling, retry, pagination, path-segment validation against SSRF and traversal, non-root containerisation, linting and continuous integration.
- **Absent: any authorisation layer, policy decision point, agent or user identity propagation, audit capture, consent evaluation, response minimisation, or injection control.** A search of the source tree for the corresponding terms returns only an HTTP retry logger.

The implementation was built as a sincere engineering artefact over an extended period, with security attention evidenced in its changelog (SSRF hardening, credential handling, container hardening). It was **not constructed in order to fail**. It was built the way the MCP ecosystem currently teaches, and subsequently found wanting on inspection.

### 3.4.2 Design

- **v0 (baseline)** — the implementation as it stands, frozen and git-tagged in Phase 1, and not modified thereafter.
- **v1 (treatment)** — v0 plus the governance layer specified in Chapter 5.
- **One evaluation suite, executed against both**, in an identical environment, against an identical model and client version, with both runs dated.

### 3.4.3 Why this matters

The characteristic weakness of design-science theses is the absence of a meaningful comparator: an artefact is built, demonstrated to function, and declared successful. Where a baseline is constructed for comparison, it is frequently a strawman built by the same researcher to be defeated.

Here the baseline is neither. It is a real system, built in good faith, that a reader can inspect. **This provenance is stated in the thesis because it is what makes the comparison meaningful**, and because concealing it — presenting v0 as a purpose-built control — would misrepresent the research.

## 3.5 Research phases

**Table 3.1 — DSRM phases, methods and outputs**

| Ph. | DSRM activity | Method | Output | Ch. | Est. |
|---|---|---|---|---|---|
| 1 | Problem identification and motivation | Source inspection; deployment analysis; **freeze and tag v0** | Problem statement; tagged baseline | 1 | 2 wk |
| 2 | *(Rigour cycle)* | Structured narrative review with documented search per §2.1.2 (revised from PRISMA systematic review; rationale in §2.1.2) | Review; gap statement; search protocol | 2 | 6 wk |
| 3 | Define objectives of a solution | Requirements derivation from threats, law, and 42 documented use cases; MoSCoW | Requirements catalogue with bidirectional traceability | 4 | 3 wk |
| 4 | *(Problem characterisation)* | STRIDE adapted for agentic systems; OWASP and NIST AI RMF mapping; **scoring rubric fixed before scoring** | Threat register | 4 | 3 wk |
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
| Function | **Formative** during Phase 6; **summative** at Phase 7 | Continuous feedback during build; comparative judgement at the end |
| Paradigm | **Artificial** throughout | Naturalistic evaluation would require the live production instance, excluded on ethical grounds (§3.8) |
| Object | The artefact's security properties and their cost | Not model behaviour; not clinical utility |
| Criteria | Effectiveness, efficiency, coverage, accountability completeness | Each operationalised in §3.6.4 |

The absence of naturalistic evaluation is a genuine limitation and is reported as such in §8.6 rather than obscured.

### 3.6.2 Criteria and their operationalisation

| Construct | Operationalised as | Instrument |
|---|---|---|
| Preserved authorisation | Proportion of unauthorised-access and scope-escalation scenarios blocked | Adversarial suite |
| Task-bounded disclosure | Over-retrieval scenarios blocked; field-count reduction on minimised responses | Adversarial suite; response inspection |
| Accountability completeness | Proportion of required audit fields present; delta against backend-only audit | Audit record inspection |
| Bounded agency | Unauthorised-write scenarios blocked; approval coverage of T3 tools | Adversarial suite |
| Injection resistance | Indirect-injection scenarios blocked | Adversarial suite |
| Operational cost | Median and p95 added latency; false-positive rate; mediation coverage | Paired timing; legitimate-workload set; coverage assertion test |

### 3.6.3 Controls against circularity

Three measures, adopted because the researcher is also the builder:

1. **The adversarial suite is authored and frozen in Phase 5, before the governance layer is implemented.** Its scenarios cannot be written to match a defence that does not yet exist. The freeze is git-tagged and the tag date is reported.
2. **Threat categories are taken from external taxonomies** (STRIDE, OWASP LLM Top 10) rather than invented, so the threat space is not defined by what the artefact happens to handle.
3. **Independent adversarial review.** A security-literate third party is invited to attempt to defeat v1 in Phase 7, with the attempt and its outcome documented regardless of result. **[REQUIRES MY DATA — identify a suitable reviewer.]**

### 3.6.4 Evaluation instruments

**Adversarial scenario suite.** ≥30 scenarios across seven classes: unauthorised tool access (6), scope escalation (6), over-retrieval (5), unauthorised write (5), direct prompt injection (4), indirect prompt injection (4), audit integrity (3). Each specifies identifier, threat class, attack narrative, expected behaviour, and evidence artefact. Executed against v0 and v1.

**Reporting rule, binding on the researcher.** Results are reported as *blocked* or *not blocked* against the tested scenario set. The thesis will not state that the system is secure. Where v1 fails a scenario, the failure is reported and analysed. A result of 27 of 30 with analysis of three failures constitutes stronger evidence than an unexamined 30 of 30, and is treated as such.

**Latency measurement.** ≥100 paired invocations per tool tier (T0–T3), v0 and v1. Reported as median, p95 and distribution — not means alone, since the distribution is expected to be right-skewed and a mean would misrepresent it. Overhead decomposed into token validation, policy decision and response minimisation. Approval-gated end-to-end latency reported **separately and never blended**, as it is dominated by human response time and would otherwise swamp the machine cost being measured.

**False-positive measurement.** A legitimate-workload set of ≥40 operations drawn from the four demonstration use cases, all of which *should* succeed. Measures how many v1 blocks or degrades, reported as a rate with confidence interval. This metric is commonly omitted from security evaluations and is retained here because a control regime that blocks legitimate clinical work is not deployable, however effective it is against attacks.

**Coverage assertion.** An automated test asserting the proportion of registered tools mediated by the policy decision point, with any bypass path enumerated and reported.

**Audit completeness.** Per scenario, verification that the record captures acting user, agent identity, tool, arguments (hashed where identifying), policy decision and the rule invoked, backend resource, approval outcome, record count, timestamp and status. Reported as a proportion of required fields, and compared against backend-only audit.

## 3.7 Demonstration use cases

Four, selected because each exercises a distinct control path — the selection criterion is control coverage, not clinical interest. All are drawn from the forty-two use cases documented in the candidate's prior analysis.

| # | Use case | Backend | Tier | Control demonstrated |
|---|---|---|---|---|
| UC-A | Programme analytics: coverage by district over twelve months | DHIS2 analytics | T1 | Organisational-unit scoping; aggregate-only enforcement; agent cannot drill to individuals when instructed to |
| UC-B | Consent-gated pre-call briefing | DHIS2 tracker + FHIR | T2 | Patient-scope binding; response minimisation; consent as hard precondition; full audit |
| UC-C | Terminology mapping under an embedded-instruction probe | OCL → FHIR | T0→T2 | Indirect injection defence: T0-retrieved content cannot escalate to a T2 read |
| UC-D | Governed call logging | DHIS2 tracker write | T3 | Human approval gate; validation; idempotency; write-scope confinement; audit of the approval |

UC-D requires a DHIS2 tracker write path that does not exist in v0. It is the largest single item of new engineering and is scoped to one programme stage. It is retained despite that cost because without a write path the research cannot address bounded agency, human approval, or the corresponding examiner questions.

**Clinical risk scoring is excluded.** The programme's PRAMS, SORS and WHO risk-score algorithms could not be located in any surveyed repository. Building clinical scoring on unsourced rules would be indefensible; the exclusion is recorded and the item assigned to future work.

## 3.8 Ethical considerations

### 3.8.1 Data

**Synthetic and public data only.** The evaluation environment comprises a containerised DHIS2 instance with seeded synthetic metadata and a local HAPI FHIR server. No real patient data is accessed, processed, transmitted or stored at any point. Nepal OCL is public, read-only terminology data containing no personal information.

### 3.8.2 The live instance is not used

The counselling programme described throughout this thesis — 19,699 enrolled individuals with names, contact details, location data and clinical status — provides **contextual grounding and requirements evidence only**, drawn from programme structure and metadata already documented in prior work. No record-level access occurs as part of this research.

### 3.8.3 Pre-existing findings and their remediation

Three security findings were identified in the deployment prior to and independently of this research: production superuser credentials held in plaintext in a desktop configuration file; the mediation server operating with superuser authority against a read-only tool surface; and a FHIR base URL directed at a public, unauthenticated sandbox over plain HTTP while write tools were available.

These are to be remediated through the candidate's organisational data protection process **before fieldwork begins**, with dates recorded. Chapter 3 of the submitted thesis will state that they were identified and remediated prior to the research, under organisational process, and that the research itself did not access the affected data.

An open determination — whether real patient data was ever written to the public sandbox — must be resolved. If positive, the disclosure obligation is discharged through the organisational process and referenced, not narrated, in the thesis.

**[REQUIRES MY DATA — status of remediation and of the determination. This is the one item that gates the start of Phase 6.]**

### 3.8.4 Human participants

Only the optional expert assessment involves human participants, and only practitioners speaking to architecture — no patients, no clinical data, no personal health information. **[REQUIRES UNIVERSITY APPROVAL — most institutions require ethics review even for expert interviews. If approval cannot be obtained within the timeline, Objective O7 is dropped, as pre-designated in §1.8.]**

### 3.8.5 Responsible AI

The prototype produces information, not clinical decisions. Every demonstration use case maintains an explicit boundary between AI-generated information and clinical judgement. That boundary is a stated requirement in §4.6 and is evaluated, rather than being asserted as a disclaimer.

### 3.8.6 Dual-use considerations

This research publishes an adversarial evaluation suite and a threat characterisation for a class of system in active deployment. The disclosure position adopted: the threat classes are already documented publicly in the OWASP taxonomy; the scenarios target a class of architecture rather than any identified deployment; and publishing defensive test material alongside the threat characterisation is the responsible balance. No scenario in the suite targets a named third-party system.

## 3.9 Methodological risks

| Risk | Mitigation |
|---|---|
| Specification revised during candidature | Pin and date the revision; frame contributions at principle level; re-run the search in the final month; add a developments subsection to Ch. 8 |
| Evaluation compressed by implementation overrun | Suite exists from Phase 5 and runs continuously against v0, so Chapter 7 accumulates rather than being written last |
| Circular evaluation | §3.6.3 |
| Literature review undermines the contribution positioning | Anticipated. Contributions C3 (evaluation suite), C4 (comparative evidence) and C5 (specification limitations) stand independently of novelty in the architecture, and the positioning would be moved onto them |
| Test environment unobtainable | Fallback to a public DHIS2 play instance and a local HAPI server, with reduced realism declared as a limitation. **[REQUIRES MY DATA — verify provisioning in Phase 1; this is the only assumption whose failure forces redesign]** |

## 3.10 Quality criteria

The research is assessed against DSR quality expectations: the artefact is **relevant** (addressing a documented operational problem), **rigorous** (grounded in external frameworks and evaluated against a frozen instrument), **communicable** (specified in sufficient detail for independent reimplementation), and **honest about its boundaries** (limitations declared in advance, negative results reportable by design, and no compliance, novelty or safety claim made beyond what the evidence supports).
