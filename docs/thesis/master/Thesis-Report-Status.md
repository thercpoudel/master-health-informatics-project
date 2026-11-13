# Thesis Report Status

**Thesis:** Design and Evaluation of an MCP-Based Governance Framework for Secure AI-Agent Access to Interoperable Digital Health Systems in Nepal
**Candidate:** RC Poudel · 12 credits
**Report version:** Master working draft v1.0
**Status date:** September 21, 2026
**Target presentation:** End of November 2026

---

## 1. Position in one paragraph

The research design is complete and the software baseline is built, tested, and independently verifiable. The governance layer that constitutes the technical contribution has not been implemented, and no evaluation results exist. Of the nine research phases, phases 1, 3, 4 and 5 are substantially complete, phase 2 is designed but not executed, and phases 6 through 9 have not begun. The remaining work is largely execution against a pre-registered plan rather than open-ended design, which is a better position than the reverse — but ten weeks is a compressed schedule for it, and the plan carries almost no slack.

---

## 2. What has been completed

**Software (verifiable at commit `fd58001`)**

- MCP server with three independent connectors: DHIS2 (13 tools), HL7 FHIR R5 (11 tools), Nepal Open Concept Lab (37 tools) — **61 tools**, 5 resources, 7 prompts, 4,023 lines of Python.
- **69 of 69 tests passing**; linting clean; continuous integration configured.
- Security hardening present and verified: path-segment validation against SSRF and traversal in all three clients, off-host request refusal, environment-only credentials, non-root container, TLS by default.
- Docker deployment; stdio and streamable-HTTP transports.

**Research design**

- Problem statement, research questions RQ1–RQ6, objectives O1–O7, scope and limitations.
- Design Science Research methodology with baseline/treatment comparison and three declared controls against circularity.
- Requirements (functional, security, privacy, governance) and a risk-tier classification of all 61 tools.
- Eight-component reference architecture with trust boundaries, authorization model, response gate, approval gate and audit design.
- Evaluation design with instruments, procedures, counts and reporting rules fixed in advance.
- Adversarial self-review anticipating twenty examination questions.

**Evidence and documentation produced**

- **Appendix H — baseline verification.** Reproducible confirmation that the artifact is as described and that every governance control specified by the research is absent. Commands and outputs recorded.
- **Expert assessment questionnaire** — 85 items across 11 sections, with participant information, consent, question-to-objective mapping and a fixed analysis procedure.
- **Master thesis report** consolidating all nine chapters, references and appendices into one APA-formatted document.
- Planning set: scope and feasibility analysis, ten-week work plan, evaluation and test plan, implementation progress tracker, supervisor review questionnaire, presentation outline, final-week schedule.

---

## 3. What is currently being worked on

Nothing is in progress. The next phase begins in Week 1 of the schedule (September 21–27, 2026). This is stated plainly rather than described as work underway.

---

## 4. What remains

| Priority | Item | Chapter | Scheduled |
|---|---|---|---|
| **Critical** | Freeze and tag the baseline; commit the thesis documents to version control | 6 | Week 1 |
| **Critical** | Provision the containerized DHIS2 and HAPI FHIR test environment | 7 | Week 1 |
| **Critical** | Author and freeze the adversarial suite and legitimate-workload set **before** implementation begins | 7 | Week 3 |
| **Critical** | Implement the governance layer — 0 of 8 components built | 6 | Weeks 4–6 |
| **Critical** | Execute the evaluation against both versions | 7 | Weeks 7–8 |
| **Critical** | Write Chapter 7 and revise Chapters 8 and 9 against actual data | 7, 8, 9 | Week 9 |
| **High** | Execute the structured literature search | 2 | Weeks 2–6 |
| **High** | Complete the threat register (12 of at least 20 drafted) and the requirements catalog | 4 | Week 2 |
| **High** | Submit the ethics application | 3 | Week 1 |
| **Medium** | Render 21 outstanding figures | 1–8 | Week 3 |
| **Medium** | Verify all reference details; cite exact specification versions | References | Week 9 |
| **Medium** | Correct known documentation defects (see §7) | 3, 4, 6 | Week 2 |

---

## 5. Missing evidence

| # | Evidence | Consequence if not obtained |
|---|---|---|
| 1 | All experimental results | Chapters 7, 8 and 9 cannot be defended. This is the central deficiency |
| 2 | Literature search output | The gap, novelty positioning and contribution claim remain arguments rather than findings |
| 3 | Specification-limitation register | A headline finding for RQ3 would be lost |
| 4 | Audit record samples | The accountability argument would rest on design alone |
| 5 | Expert assessment responses | Objective O7 unfulfilled; RQ6 answered by argument only |
| 6 | Independent adversarial review | The circularity defense weakens materially |
| 7 | Clinical classification of degraded results | The safety argument remains an engineering claim |

---

## 6. Missing documents

| # | Document | Owner |
|---|---|---|
| 1 | Institutional declaration wording, including any AI-use disclosure | Institution |
| 2 | Approval and certification page | Institution |
| 3 | Acknowledgments | Candidate |
| 4 | Ethics approval reference | Ethics committee |
| 5 | Remediation record for pre-existing findings F1–F3 (Appendix J) | Candidate |
| 6 | Institutional proposal form, if one is required beyond the existing framework | Supervisor |

---

## 7. Known defects to correct

| # | Defect | Location |
|---|---|---|
| 1 | Continuous integration triggers on branch `main`; the repository branch is `master`, so CI has never run on push | `.github/workflows/ci.yml` |
| 2 | Thesis documents are untracked in git | repository |
| 3 | No git tags exist; the baseline is not frozen | repository |
| 4 | "4 resources and 6 prompts" stated; verified counts are 5 and 7 | Chapter 6 §6.3; Chapter 3 §3.4.1 |
| 5 | Tier table counts T3 as 5 tools, including one that does not exist in v0 | Chapter 4 §4.8 |
| 6 | `LICENSE` is empty while the package metadata declares MIT | `LICENSE` |
| 7 | Mixed British and US spelling across the working documents | all chapters |

Defect 7 is resolved in the master report, which is normalized to US English. The underlying chapter files are unchanged.

---

## 8. Evaluation still required

All of it. Specifically:

| Instrument | Volume | Status |
|---|---|---|
| Adversarial scenarios | ≥30 across 7 classes, ≥3 runs each, both versions (≥180 executions) | Not authored |
| Legitimate-workload operations | ≥40 across four use cases | Not authored |
| Latency measurement | ≥100 paired invocations per tier across 5 tiers | Not executed |
| Coverage assertion | ≥90% of 62 tools traversing the policy decision point | Not built |
| Audit completeness comparison | Field-by-field against backend-only audit | Not executed |
| Expert assessment | 3–5 practitioners | Not approved, not administered |
| Independent adversarial review | One security-literate third party | Reviewer not identified |

---

## 9. Questions requiring supervisor guidance

Consolidated from the supervisor review questionnaire. The five marked **blocking** should be answered first.

| # | Question | Priority |
|---|---|---|
| 1 | What does the 12-credit weighting correspond to in study hours? | **Blocking** |
| 2 | What is the formal submission deadline, and does it precede the presentation? | **Blocking** |
| 3 | What is the presentation date and format? | **Blocking** |
| 4 | What is the ethics route for a practitioner questionnaire, and its realistic turnaround? | **Blocking** |
| 5 | Has the proposal been formally submitted or approved, and is a separate institutional form required? | **Blocking** |
| 6 | Is the full scope approved, and are the seven contingency triggers accepted — in particular that freezing the evaluation suite before implementation is not tradeable against schedule? | High |
| 7 | Can you introduce a security-literate third party for the independent adversarial review? | High |
| 8 | Can you introduce a practicing clinician to classify degraded results for clinical materiality? | Medium |
| 9 | Are CISA and AAISM required frameworks, or may AAISM be dropped? | Medium |
| 10 | Should detection and incident response be designed in Chapter 5, or explicitly excluded in §1.9? | Medium |
| 11 | Citation style, word count, chapter format, and spelling convention | Medium |
| 12 | Is the software artifact examinable, and should the repository be submitted, linked or archived? | Medium |

---

## 10. Recommended next actions

**This week (Week 1, September 21–27)**

1. Tag the baseline: `git tag -a v0-baseline -m "Baseline artifact for thesis evaluation" fd58001`. Until this is done, the comparison on which the thesis rests is not protected.
2. Commit `docs/` to version control.
3. Correct the continuous integration branch trigger.
4. Provision the test environment; this retires the one assumption whose failure would force a redesign.
5. Submit the ethics application with the drafted questionnaire.
6. Send the supervisor the master report, the progress report and the two questionnaires, and obtain answers to the five blocking questions.

**Weeks 2–3**

7. Complete the threat register and requirements catalog.
8. Execute the literature search, beginning with MCP and agent-mediation security, since that search determines whether the contribution positioning holds.
9. Author and freeze the evaluation suites, and have the supervisor review them before the freeze.

**The single most important sequencing rule.** Do not begin implementing the governance layer until the evaluation suite is authored and tagged. Building first and testing afterwards converts the evaluation into a demonstration of what already works, and that weakness cannot be repaired later in the project.

---

## 11. Honest assessment

The strongest features of this project are that the problem is real and documented rather than hypothesized, the baseline is a genuine system rather than a straw man built to be defeated, and the evaluation is designed to be capable of producing an unfavorable result. Those are unusual at this stage and they are worth protecting.

The weakness is simple and singular: **nothing has been measured yet.** Every claim in Chapters 8 and 9 currently rests on a design rather than on evidence. The remaining ten weeks exist to change that, and the greatest risk is not that the results are unfavorable — an unfavorable result, reported and analyzed, is a defensible thesis — but that implementation absorbs the time and the evaluation is compressed into the final fortnight. The work plan is structured specifically to prevent that, by ensuring the evaluation suite exists from Week 3 and runs continuously from that point.
