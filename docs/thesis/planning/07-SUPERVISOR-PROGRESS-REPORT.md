# Supervisor Progress Report

**Thesis:** Design and Evaluation of an MCP-Based Governance Framework for Secure AI-Agent Access to Interoperable Digital Health Systems in Nepal
**Candidate:** RC Poudel
**Program:** Master of Health Informatics · 12 credits
**Report date:** September 21, 2026
**Reporting period:** Project inception to date
**Target:** Presentation by end of November 2026

---

## 1. Summary

The research design is complete and the software baseline is built, tested, and verified. The governance layer that constitutes the thesis's technical contribution has not yet been implemented, and no evaluation results exist.

In terms of the nine research phases in `03-METHODOLOGY.md` §3.5: Phases 1, 3, 4 and 5 are substantially complete or well advanced; Phase 2 (literature review) has been designed but not executed; Phases 6 to 9 have not begun.

The position is, in short, that the design work is done and the execution work is not. The remaining ten weeks are allocated in `02-WORK-PLAN-AND-TIMELINE.md`.

---

## 2. What is complete

### 2.1 Software baseline (v0) — complete and verified

| Item | Status |
|---|---|
| MCP server with three independent connectors | Complete |
| DHIS2 connector — 13 tools | Complete, read-only by design |
| FHIR R5 connector — 11 tools | Complete, including CRUD |
| Terminology connector (Nepal OCL) — 37 tools | Complete, read-only by construction |
| Total registered tools | **61**, verified by source inspection |
| Resources / prompts | 5 / 7 |
| Source size | 4,023 lines Python |
| Tests | **69 passing**; lint clean |
| Transports | stdio and streamable-HTTP |
| Deployment | Docker image, non-root user |
| Commit | `fd58001`, dated August 2, 2026 |

The baseline includes real security work — SSRF and path-traversal hardening across all three HTTP clients, off-host request refusal, environment-only credential handling, container hardening — and demonstrably includes none of the governance controls the thesis specifies. Both facts are verified and reproducible; the commands and their outputs are recorded in `appendices/APPENDIX-H-BASELINE-VERIFICATION.md`.

### 2.2 Research design — complete

| Document | Content |
|---|---|
| `STAGE-2-RESEARCH-FRAMEWORK.md` | Proposal-grade framework: title, problem, gap, questions, objectives, methodology, contributions, risk register |
| `01-INTRODUCTION.md` | Background, problem statement, RQ1–RQ6, O1–O7, scope, limitations |
| `03-METHODOLOGY.md` | Design Science Research justification, baseline/treatment design, FEDS positioning, controls against circularity, evaluation instruments, ethics |
| `04-REQUIREMENTS-AND-THREAT-ANALYSIS.md` | Actors, functional/security/privacy requirements, threat register, risk tiering of all 61 tools |
| `05-PROPOSED-ARCHITECTURE.md` | Eight components, three trust boundaries, four-dimensional authorization model, response gate, audit schema |
| `06-PROTOTYPE-IMPLEMENTATION.md` | Baseline documented; v1 implementation approach specified |
| `07-EVALUATION-AND-RESULTS.md` | Full evaluation design; instruments, procedures, reporting rules |
| `12-EXAMINER-REVIEW.md` | Adversarial self-review anticipating twenty examination questions |

### 2.3 Planning and supporting documents — created this period

`01-SCOPE-AND-FEASIBILITY.md` · `02-WORK-PLAN-AND-TIMELINE.md` · `03-EVALUATION-AND-TEST-PLAN.md` · `04-IMPLEMENTATION-PROGRESS.md` · `05-SUPERVISOR-REVIEW-QUESTIONNAIRE.md` · `06-PRESENTATION-OUTLINE.md` · `appendices/APPENDIX-E-EXPERT-ASSESSMENT-QUESTIONNAIRE.md` · `appendices/APPENDIX-H-BASELINE-VERIFICATION.md` · `results/RESULTS-AND-FINDINGS-TEMPLATE.md`

---

## 3. What is not complete

Stated without qualification, because an accurate account of what is missing is more useful than a favorable one.

| Item | Status | Consequence |
|---|---|---|
| **Governance layer (v1)** | **0 of 8 components built** | The technical contribution does not yet exist |
| **Evaluation results** | **None** | Chapter 7 is scaffolding; Chapters 8 and 9 cannot be defended |
| **Literature review** | Search protocol designed; **search not executed** | The gap claim, novelty positioning and contribution claim are currently arguments rather than findings |
| Threat register | 12 of ≥20 threats drafted | Chapter 4 incomplete |
| Requirements catalogue | Abridged in Chapter 4; full catalogue pending | Appendix B incomplete |
| Adversarial suite | Designed; **not authored, not frozen** | Gates the implementation — must precede it |
| Legitimate-workload set | Designed; not authored | Same |
| Test environment | **Not provisioned** | Gates Phases 6 and 7 |
| Ethics approval | **Not applied for** | Gates Objective O7 |
| Figures | 2 of 23 drafted in text; none rendered | Chapters 1–8 |
| Front matter | Institution, supervisor, dates not recorded | Requires supervisor input |

---

## 4. Key decisions taken this period

**Scope confirmed at full extent.** The documented programme — six research questions, seven objectives, eight architecture components, ≥30 adversarial scenarios, ≥40 legitimate operations, the DHIS2 write path, and the expert assessment — is retained in full. The feasibility analysis (`01-SCOPE-AND-FEASIBILITY.md` §3) states openly that this compresses the documented 35-week plan into ten weeks, and identifies where the pressure falls.

**Contingency triggers pre-designated.** Rather than descoping now or discovering an overrun later, seven triggers (T1–T7) with fixed checkpoint dates specify in advance what is relinquished and when. Trigger T3 — that the evaluation suite is frozen before the governance layer is built — is proposed as non-overridable, because building before freezing invalidates the comparison on which the results chapters depend, and that damage cannot be repaired afterwards.

---

## 5. Risks

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R1 | Implementation consumes the available time and evaluation is compressed into the final fortnight | **High** | **High** | Suites exist from Week 3 and run against v0 from that point, so Chapter 7 accumulates during the build rather than after it |
| R2 | Ethics approval not obtained in time for O7 | Medium | Medium | Instrument drafted and ready to submit in Week 1; trigger T2 drops O7 if turnaround exceeds six weeks |
| R3 | Test environment cannot be provisioned | Low | **High** | Trigger T1: fall back to a public DHIS2 play instance and local HAPI, declaring reduced realism as a limitation |
| R4 | Eight components cannot be built in three weeks | Medium | High | Trigger T4 defers the approval gate and the DHIS2 write path, retaining the five components carrying the core argument |
| R5 | Literature review does not support the novelty positioning | Low | Medium | Contributions C3–C5 (the evaluation suite, the comparative evidence, the specification-limitation register) stand independently of the positioning |
| R6 | Provenance tagging proves advisory rather than protocol-enforced | Medium | Medium | Determined in Week 4 from the specification, before building toward a claim that cannot be made; §5.7 and the abstract are then narrowed to what is delivered |
| R7 | No independent adversarial reviewer identified | Medium | Medium | Requested from the supervisor (SD-10) |

---

## 6. Immediate next steps — Week 1 (September 21–27)

1. Freeze and tag the baseline (`v0-baseline` at `fd58001`) and commit the thesis documents to version control.
2. Correct the CI branch trigger, which currently means continuous integration has never run on push.
3. Provision the containerized DHIS2 and HAPI FHIR test environment.
4. Submit the ethics application with the draft expert-assessment instrument.
5. Obtain the institutional parameters and decisions listed in `05-SUPERVISOR-REVIEW-QUESTIONNAIRE.md`.
6. Complete Appendix H with the tag reference.

---

## 7. What is requested from the supervisor

| # | Request | Needed by |
|---|---|---|
| 1 | Review of the scope decision and the contingency triggers, including whether T3 is accepted as non-overridable | Week 1 |
| 2 | Institutional parameters: credit hours, submission deadline, presentation date, word count, format, citation style | Week 1 |
| 3 | The ethics route and its realistic turnaround, and comment on the draft questionnaire | Week 1 |
| 4 | Confirmation of the proposal's status, and any institutional proposal form still required | Week 1 |
| 5 | Review of the evaluation design before the suites are frozen | Week 3 |
| 6 | Introduction to a security-literate third party for the independent adversarial review | Week 3 |
| 7 | Introduction to a practicing clinician to classify degraded results for clinical materiality | Week 4 |
| 8 | Whether CISA and AAISM are required frameworks, and whether detection and response should be designed or explicitly excluded | Week 2 |

---

## 8. Assessment

The unusual feature of this project is that the difficult intellectual work — problem definition, threat characterization, architecture, and above all an evaluation design capable of producing an unfavorable result — is complete, while the execution is not. That is a better position than the reverse, since what remains is largely execution against a pre-registered plan rather than open-ended design.

The honest qualification is that ten weeks is a compressed schedule for the full programme, and the plan carries essentially no slack. The contingency triggers exist so that if the schedule does not hold, the response is a decision taken against criteria fixed in advance rather than an improvisation under pressure.
