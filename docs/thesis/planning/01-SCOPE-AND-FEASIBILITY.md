# Scope Confirmation and Feasibility Analysis

**Thesis:** Design and Evaluation of an MCP-Based Governance Framework for Secure AI-Agent Access to Interoperable Digital Health Systems in Nepal
**Candidate:** RC Poudel
**Credit weighting:** 12 credits **[To Be Verified — credit system (ECTS or other) and the nominal study hours it represents]**
**Prepared:** September 21, 2026
**Status:** For supervisor review and sign-off

> **Spelling note.** This document and the other planning documents use US English, as requested. Chapters 1–12 of the manuscript currently use British spelling (*authorisation*, *minimisation*, *organisation*). A single convention must be chosen before submission. This is flagged as decision **SD-18** in the supervisor review questionnaire.

---

## 1. Purpose

This document records the scope decision for the thesis and analyzes whether that scope is deliverable within the available time. It exists because the research framework in `03-METHODOLOGY.md` §3.5 estimates approximately 35 weeks of work, and the candidate's target is a presentation by the end of November 2026 — approximately ten weeks from the date of this document.

The purpose is not to argue for a reduction. The scope decision has been taken: **full scope as documented is retained.** The purpose is to state honestly what that requires, where the schedule is under pressure, and what will be relinquished first if the pressure is not absorbed — so that any descoping is a decision taken against pre-declared triggers rather than an overrun discovered in the final fortnight.

---

## 2. Scope decision

**Confirmed: the scope documented in `STAGE-2-RESEARCH-FRAMEWORK.md` and `01-INTRODUCTION.md` is retained in full.**

| Element | Documented | Retained |
|---|---|---|
| Research questions | RQ1–RQ6 | All six |
| Objectives | O1–O7 (O7 optional) | All seven, including the optional expert assessment |
| Architecture components | 8 (identity, PDP, request gate, approval gate, credential broker, connectors, response gate, audit sink) | All eight |
| Adversarial scenarios | ≥30 across 7 classes | ≥30 |
| Legitimate-workload operations | ≥40 across UC-A to UC-D | ≥40 |
| Latency measurement | ≥100 paired invocations per tier, 5 tiers | As documented |
| DHIS2 write path (UC-D) | 1 narrow validated stage write | Retained |
| Literature review | Structured search with PRISMA flow | Retained |
| Independent adversarial review | Security-literate third party | Retained |

No element of the documented research programme is descoped by this decision.

---

## 3. Feasibility analysis

### 3.1 The arithmetic

The documented plan is stated in calendar weeks, not in hours, and `03-METHODOLOGY.md` §3.5 does not declare an assumed weekly intensity. The comparison below therefore holds total effort constant and varies intensity, which is the only honest way to read it.

| Quantity | Value |
|---|---|
| Documented calendar duration, Phases 1–9 | ~35 weeks (32 excluding Phase 8) |
| Available calendar duration | 10 weeks (Sep 21 – Nov 30, 2026) |
| Compression factor | ~3.2× |
| Nominal hours for 12 credits | **[To Be Verified]** — if 12 ECTS, approximately 300–360 hours |
| Implied weekly intensity if 12 ECTS over 10 weeks | ~30–36 hours per week, sustained |

**The conclusion this supports.** If the 12-credit weighting corresponds to roughly 300–360 hours and that time is genuinely available at 30–36 hours per week, the total effort is not obviously out of reach. What is out of reach is the *calendar sequencing* as written, because several phases are specified to run consecutively when they must now run concurrently. The plan in `02-WORK-PLAN-AND-TIMELINE.md` resolves this by parallelizing the phases that use different faculties — literature review alongside implementation — and by compressing the three phases identified below.

### 3.2 Where the compression falls

| Phase | Documented | Allocated | Compression | Assessment |
|---|---|---|---|---|
| 1 — Problem identification, freeze v0 | 2 wk | 0.5 wk | 4× | Achievable. Most of the work is already done; what remains is tagging and environment provisioning |
| 2 — Literature review | 6 wk | 5 wk, run in parallel | 1.2× | Achievable only in parallel. Cannot be compressed further without weakening the gap claim |
| 3 — Requirements | 3 wk | 1 wk | 3× | Achievable. The catalogue is largely drafted in `04-…` §4.3–4.6; what remains is completion and traceability |
| 4 — Threat register | 3 wk | 1 wk | 3× | Achievable. 12 of ≥20 threats drafted; the rubric is fixed |
| 5 — Architecture final + **suite freeze** | 4 wk | 1.5 wk | 2.7× | **Tight and non-negotiable in ordering.** The suite must be frozen before Phase 6 begins |
| 6 — Build v1 | 6 wk | 3 wk | 2× | **The principal risk.** Eight components plus the DHIS2 write path |
| 7 — Evaluation | 4 wk | 2 wk | 2× | **The second risk.** ≥30 scenarios × ≥3 runs × 2 versions, plus ≥500 paired latency invocations |
| 8 — Expert assessment (O7) | 3 wk | Overlapped, W7–W9 | — | **Gated by ethics approval, not by effort.** See §3.3 |
| 9 — Communication and writing | 4 wk | 2 wk | 2× | Achievable if Chapter 7 accumulates during Phase 7 rather than after it |

### 3.3 The one item whose feasibility does not depend on effort

**Objective O7 (expert assessment) is gated by institutional ethics approval, and ethics turnaround is outside the candidate's control.** `03-METHODOLOGY.md` §3.8 and `11-APPENDICES.md` Appendix E both record this as requiring university approval.

If the institution's ethics review takes longer than approximately four weeks, O7 cannot be executed within the schedule regardless of how much effort is available. The application must therefore be submitted in **Week 1**, and the instrument must exist at that point — which is why `appendices/APPENDIX-E-EXPERT-ASSESSMENT-QUESTIONNAIRE.md` has been drafted now rather than later.

**[To Be Verified — the institution's ethics review process, required forms, and typical turnaround. This is the single most time-critical unknown in the plan.]**

### 3.4 Assumptions carried

These are the Stage 2 assumptions (A1–A6) as they now stand, with their current status.

| # | Assumption | Status |
|---|---|---|
| A1 | Findings F1–F3 remediated before fieldwork | **[To Be Verified]** — no remediation record exists in the repository |
| A2 | Institution permits a design-science thesis with an examinable artifact; APA 7 | **[To Be Verified]** |
| A3 | CISA and AAISM were candidate additions, not supervisor requirements | **[To Be Verified]** — decision SD-05 |
| A4 | Nepal's Individual Privacy Act, 2075 (2018) is the applicable instrument | **[To Be Verified]** |
| A5 | Containerized DHIS2 and local HAPI FHIR can be provisioned | **[To Be Verified]** — must be retired in Week 1; the only assumption whose failure forces redesign |
| A6 | Evaluation targets a single named MCP client and model version | Accepted; both to be recorded in §7.1 |

---

## 4. Pre-designated contingency triggers

Full scope is retained. If it cannot be held, the order in which elements are relinquished is fixed **now**, before the data exists, so that the decision is not made under pressure and post-hoc.

Each trigger has a checkpoint date and a single pre-decided consequence.

| # | Checkpoint | Date | Condition | Pre-decided consequence |
|---|---|---|---|---|
| **T1** | End of Week 1 | Sep 27 | Test environment (A5) not provisioned | Fall back to a public DHIS2 play instance and a local HAPI server; declare reduced realism as a limitation in §8.6. Do not delay Phase 5 |
| **T2** | End of Week 2 | Oct 4 | Ethics application not submitted, or turnaround confirmed as >6 weeks | **Drop O7.** Remove §7.8 and Appendix E; state the omission and its reason in §1.9 and §8.6, as pre-designated in §1.8 |
| **T3** | End of Week 3 | Oct 11 | Adversarial suite and legitimate-workload set not authored and frozen | **Halt Phase 6.** Do not begin building the governance layer. The freeze-before-build ordering is the thesis's principal control against circularity (§3.6.3) and is not tradeable against schedule |
| **T4** | End of Week 5 | Oct 25 | Fewer than 5 of the 8 components functioning end to end | Defer ④ approval gate and the UC-D DHIS2 write path to future work. Retain ①②③⑦⑧. Record the deferral in §6.5 and §9.6, and reduce the scenario classes accordingly |
| **T5** | End of Week 6 | Nov 1 | v1 not feature-complete against the retained component set | Reduce latency measurement from ≥100 paired invocations across 5 tiers to ≥50 across 3 tiers (T0, T1, T2); report the reduced n and its effect on precision |
| **T6** | End of Week 7 | Nov 8 | Adversarial suite not fully executed against both v0 and v1 | Reduce runs per scenario from ≥3 to 3 for a prioritized subset and report per-run outcomes for that subset only, stating explicitly which scenarios were run fewer times |
| **T7** | End of Week 8 | Nov 15 | Literature review not complete | Report Chapter 2 with the search executed but the synthesis abbreviated; state the gap claim as provisional and re-verified only to the date reached |

**Binding rule.** Trigger T3 is not subject to override. Every other trigger may be reconsidered with the supervisor; T3 may not, because building before freezing the suite invalidates the comparison on which Chapters 7, 8 and 9 rest, and that damage is not recoverable afterwards.

---

## 5. What is explicitly out of scope

Restated from `01-INTRODUCTION.md` §1.9 for the supervisor's convenience. These are not descoping decisions taken under schedule pressure; they are delimitations of the research.

- Model behavior, clinical accuracy, and hallucination — the unit of analysis is the mediation boundary, not the model.
- Clinical outcomes and health impact.
- Naturalistic evaluation against a live production instance, excluded on ethical grounds (§3.8).
- Authoring, editing, or publishing terminology — the OCL connector is read-only by construction.
- Detection and incident response. **[To Be Completed — Chapter 12 Q4 records that this is currently neither designed nor excluded. A decision is required: add it to Chapter 5 as designed-not-implemented, or exclude it explicitly in §1.9 with a stated reason. Decision SD-06.]**

---

## 6. Sign-off

| Item | Response |
|---|---|
| Scope as stated in §2 approved | **[To Be Completed — supervisor]** |
| Contingency triggers in §4 approved | **[To Be Completed — supervisor]** |
| Trigger T3 accepted as non-overridable | **[To Be Completed — supervisor]** |
| Date | **[To Be Completed]** |
