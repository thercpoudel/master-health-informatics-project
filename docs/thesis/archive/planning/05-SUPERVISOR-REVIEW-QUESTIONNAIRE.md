# Supervisor Review Questionnaire

**Thesis:** Design and Evaluation of an MCP-Based Governance Framework for Secure AI-Agent Access to Interoperable Digital Health Systems in Nepal
**Candidate:** RC Poudel
**Prepared:** September 21, 2026
**Purpose:** To capture the decisions and institutional parameters the thesis cannot proceed without

---

## How to use this document

This is a decision-capture instrument, not a research instrument. It lists the points on which the candidate cannot proceed without a supervisory decision or an institutional fact, together with the candidate's own recommendation where one exists.

Items marked **BLOCKING** prevent work from continuing or force rework if answered late. Items marked **Week 1** are needed within the first week of the schedule in `02-WORK-PLAN-AND-TIMELINE.md`.

Brief answers are sufficient. A one-word response to most items is adequate.

---

## Part A — Institutional parameters

These are facts, not judgments. The thesis front matter and several planning documents cannot be completed without them.

| # | Item | Priority | Candidate's current assumption | Response |
|---|---|---|---|---|
| **SD-01a** | Institution and department | Week 1 | Not recorded | |
| **SD-01b** | Degree program (full title) | Week 1 | Master of Health Informatics | |
| **SD-01c** | Supervisor name and title as they should appear | Week 1 | Not recorded | |
| **SD-01d** | What does the 12-credit weighting correspond to in study hours? | **BLOCKING** | Assumed ~300–360 hours if ECTS | |
| **SD-01e** | Formal manuscript submission deadline | **BLOCKING** | Assumed Week 10 (Nov 23–29, 2026) | |
| **SD-01f** | Presentation / defense date | **BLOCKING** | Assumed on or before Nov 30, 2026 | |
| **SD-01g** | Word-count limit or range | Week 1 | Not recorded | |
| **SD-01h** | Required chapter structure, if prescribed | Week 1 | 9 chapters + appendices, as drafted | |
| **SD-01i** | Required declaration wording, including any AI-use disclosure | Week 2 | Not recorded | |

---

## Part B — Research scope and design

| # | Decision required | Priority | Candidate's position | Response |
|---|---|---|---|---|
| **SD-02** | Is the scope in `01-SCOPE-AND-FEASIBILITY.md` §2 approved — all six research questions, seven objectives, and eight architecture components, retained in full? | **BLOCKING** | Retained at full scope, per the candidate's decision. The feasibility analysis in §3 states honestly where the schedule is under pressure | |
| **SD-03** | Are the pre-designated contingency triggers (T1–T7) accepted, and is trigger **T3** accepted as non-overridable? | **BLOCKING** | T3 — that the evaluation suite is frozen before the governance layer is built — is the principal control against circularity and should not be tradeable against schedule | |
| **SD-04** | Has the proposal (`STAGE-2-RESEARCH-FRAMEWORK.md`) been formally submitted or approved? If a separate institutional proposal form is required, please supply it | **BLOCKING** | No record of submission exists in the project | |
| **SD-05** | Were CISA and AAISM your requirement or the candidate's addition? | Week 2 | Assumed the candidate's addition (Assumption A3). Recommendation: drop AAISM; cite CISA once as a named document. NIST AI RMF, ISO/IEC 42001 and ISO/IEC 23894 carry the substance | |
| **SD-06** | Detection and incident response are currently **neither designed nor excluded**. Should they be added to Chapter 5 as designed-not-implemented, or excluded explicitly in §1.9 with a stated reason? | Week 2 | Recommendation: exclude explicitly in §1.9. Prevention and recording are what the artifact delivers; claiming detection without building it would be worse than scoping it out | |
| **SD-07** | Is RQ6 (generalization) to be answered by reasoned argument from the tier model, or does it require additional empirical work? | Week 2 | Reasoned argument, as currently drafted in §8.5 | |

---

## Part C — Evaluation

| # | Decision required | Priority | Candidate's position | Response |
|---|---|---|---|---|
| **SD-08** | Is the evaluation design in `03-EVALUATION-AND-TEST-PLAN.md` adequate for a 12-credit thesis — ≥30 adversarial scenarios, ≥40 legitimate operations, ≥100 paired latency invocations per tier? | **Week 3** | Adequate and retained in full. These counts are pre-registered and will be frozen in Week 3 | |
| **SD-09** | Are the judgment rules in §5.4 accepted — in particular, that results are reported per run rather than as a modal outcome, and that the thesis will not state that the system is secure? | **Week 3** | Accepted as written | |
| **SD-10** | Can you suggest or introduce a **security-literate third party** to attempt to defeat v1 outside the frozen suite? | **Week 3** | None identified. `12-EXAMINER-REVIEW.md` Q7 notes that dropping this step materially weakens the anti-circularity argument | |
| **SD-11** | Can you suggest a **practicing clinician** to classify degraded results for clinical materiality? | Week 4 | None identified. Approximately 1–2 hours of their time | |

---

## Part D — Ethics and the expert assessment (Objective O7)

| # | Decision required | Priority | Candidate's position | Response |
|---|---|---|---|---|
| **SD-12** | What is the institutional ethics process for a questionnaire administered to 3–5 professional practitioners commenting on a software architecture? No patients, no clinical data, no personal health information | **BLOCKING — Week 1** | Draft instrument prepared at `appendices/APPENDIX-E-EXPERT-ASSESSMENT-QUESTIONNAIRE.md` and ready to submit | |
| **SD-13** | What is the realistic turnaround for that approval? | **BLOCKING — Week 1** | If longer than approximately six weeks, trigger T2 applies and O7 is dropped, as pre-designated in §1.8 | |
| **SD-14** | Does the draft instrument in Appendix E cover what you would expect, and would you change any item? | Week 2 | Submitted for review with this document | |
| **SD-15** | Can you suggest candidate participants (health informatics practitioners, DHIS2/FHIR implementers, health-sector security practitioners)? | Week 3 | None recruited | |
| **SD-16** | The use-case analysis records three pre-existing security findings (F1–F3) in the candidate's operational environment. What is the expected form of the remediation record required for Appendix J? | Week 2 | No remediation record currently exists in the project | |

---

## Part E — Manuscript conventions

| # | Decision required | Priority | Candidate's position | Response |
|---|---|---|---|---|
| **SD-17** | Citation style | Week 2 | Assumed APA 7th | |
| **SD-18** | **Spelling convention.** Chapters 1–12 currently use British spelling; the planning documents use US English. One convention must be applied throughout | Week 2 | Recommendation: US English throughout, applied in a single pass before submission | |
| **SD-19** | Is a software artifact examinable at this institution, and should the repository be submitted, linked, or archived? | Week 2 | Assumed examinable (Assumption A2) | |
| **SD-20** | Is the adversarial evaluation suite intended for open release as a research output (contribution C3)? Any institutional constraint on this? | Week 4 | Intended for open release | |

---

## Part F — Presentation

| # | Decision required | Priority | Candidate's position | Response |
|---|---|---|---|---|
| **SD-21** | Presentation duration and format | Week 8 | Assumed 20 minutes plus questions | |
| **SD-22** | Audience — examiners only, or a wider departmental audience? | Week 8 | Not recorded. Affects how much protocol background is required | |
| **SD-23** | Is a live demonstration expected or permitted? | Week 8 | Feasible: the injection scenario under v0 versus v1 is the most direct demonstration of the contribution | |

---

## Part G — Open comments

Any concern about the direction, the framing, the contribution claim, or the schedule that is not captured above:

**Response:**

---

| | |
|---|---|
| Completed by | |
| Date | |
