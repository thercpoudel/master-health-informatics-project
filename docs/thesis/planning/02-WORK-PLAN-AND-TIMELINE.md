# Thesis Work Plan and Timeline

**Candidate:** RC Poudel
**Prepared:** September 21, 2026
**Target:** Thesis presentation by end of November 2026
**Scope:** Full, as documented — see `01-SCOPE-AND-FEASIBILITY.md`
**Status:** For supervisor review

> **[To Be Verified — the formal submission deadline and presentation date. This plan assumes a presentation on or before Monday, November 30, 2026, and manuscript submission in Week 10. Both dates must be confirmed against institutional regulations, which may require submission several weeks before the defense.]**

---

## 1. How to read this plan

The plan holds the full research scope (all six research questions, all seven objectives, all eight architecture components) and compresses the calendar rather than the content. It does this in two ways:

1. **Parallelization.** The literature review (Phase 2) runs concurrently with requirements, threat analysis, and implementation, because it draws on a different kind of work and does not block them.
2. **Compression.** Phases 6, 7 and 9 are compressed approximately 2× against their documented estimates.

Section 5 states plainly where the plan is under the most pressure. The contingency triggers in `01-SCOPE-AND-FEASIBILITY.md` §4 are the pre-decided responses if that pressure is not absorbed.

**One ordering constraint is absolute.** The adversarial suite and the legitimate-workload set are authored and frozen in Week 3, before any governance code is written in Week 4. This is the methodology's principal control against circularity (`03-METHODOLOGY.md` §3.6.3). It is not tradeable against schedule.

---

## 2. Timeline

Weeks run Monday to Sunday. Week 1 begins Monday, September 21, 2026.

| Wk | Dates | DSRM phase | Primary work | Deliverable due end of week |
|---|---|---|---|---|
| **1** | Sep 21–27 | 1 | Freeze and tag v0; commit `docs/` to git; fix CI branch trigger; provision test environment; **submit ethics application**; complete Appendix H | `v0-baseline` tag; Appendix H; ethics submitted; environment running |
| **2** | Sep 28–Oct 4 | 3, 4 · 2 begins | Complete threat register (12 → ≥20); complete requirements catalogue with bidirectional traceability; literature search protocol executed | Appendix B; Table 4.7 complete; search results retrieved |
| **3** | Oct 5–11 | 5 · 2 continues | Finalize architecture; **author and freeze ≥30 adversarial scenarios and ≥40 legitimate operations**; draw Figures 4.1–4.3, 5.1–5.7 | `suite-v1` tag; Appendices C and D; figures |
| **4** | Oct 12–18 | 6 · 2 continues | Build ① identity, ② PDP, ③ request gate; single interception point over tool dispatch | Components ①②③ with unit tests; coverage assertion test |
| **5** | Oct 19–25 | 6 · 2 continues | Build ⑦ response gate, ⑧ audit sink, ⑤ credential broker; minimization profiles | Components ⑤⑦⑧; Appendix F policy configuration |
| **6** | Oct 26–Nov 1 | 6 · 2 ends | Build ④ approval gate and the UC-D DHIS2 write path; complete literature synthesis | v1 feature-complete; Chapter 2 draft; Appendix A |
| **7** | Nov 2–8 | 7 · 8 | Execute adversarial suite against v0 and v1 (≥3 runs each); begin expert assessment if ethics approved | Table 7.2 populated; raw run logs |
| **8** | Nov 9–15 | 7 · 8 | Latency measurement; false-positive run; coverage and audit completeness; independent adversarial review | Tables 7.3–7.6 populated; Appendix G |
| **9** | Nov 16–22 | 9 | Write Chapter 7; revise Chapters 8 and 9 against actual results; complete specification-limitation register | Chapters 7, 8, 9; Appendix I |
| **10** | Nov 23–29 | 9 | Full manuscript assembly; abstract results sentences; proofreading; **presentation preparation and rehearsal** | Submitted manuscript; presentation deck |
| — | Nov 30 | — | **Thesis presentation** | — |

---

## 3. Milestones and dependencies

| # | Milestone | Due | Depends on | Blocks |
|---|---|---|---|---|
| **M1** | v0 frozen and tagged | Wk 1 | — | All of Chapter 7; the baseline claim itself |
| **M2** | Test environment provisioned | Wk 1 | Assumption A5 | Phases 6 and 7 |
| **M3** | Ethics application submitted | Wk 1 | Institutional process | O7 / §7.8 / Appendix E |
| **M4** | Threat register and requirements complete | Wk 2 | — | Scenario authoring (scenarios trace to threats) |
| **M5** | **Evaluation suites authored and frozen** | Wk 3 | M4 | **Phase 6 may not begin until this is done** |
| **M6** | v1 feature-complete | Wk 6 | M2, M5 | Phase 7 |
| **M7** | Adversarial results complete, v0 and v1 | Wk 7 | M6 | Chapters 7, 8, 9 |
| **M8** | All Chapter 7 measurements complete | Wk 8 | M7 | Chapter 7 write-up |
| **M9** | Manuscript complete | Wk 10 | M8 | Presentation |
| **M10** | Presentation delivered | Nov 30 | M9 | — |

**The critical path is M1 → M4 → M5 → M6 → M7 → M8 → M9.** Every day lost on M5 is a day lost at the end, because M5 gates the build and the build gates everything after it.

---

## 4. Week 1 in detail

Week 1 carries disproportionate weight: it retires the two assumptions that could force a redesign, and it starts the one process whose duration is outside the candidate's control.

| # | Task | Output | Notes |
|---|---|---|---|
| 1.1 | Commit `docs/` to git | Tracked thesis package | Currently untracked; the entire thesis is outside version control |
| 1.2 | Fix `.github/workflows/ci.yml` trigger `main` → `master` | Green CI run | CI has never run on push; the branch is `master` |
| 1.3 | Tag v0: `git tag -a v0-baseline -m "..." fd58001` and push | Tag and date recorded in §7.1 | **Must happen before any governance code exists** |
| 1.4 | Complete Appendix H from the verification evidence already gathered | `appendices/APPENDIX-H-BASELINE-VERIFICATION.md` | Drafted; needs the tag reference added |
| 1.5 | Provision DHIS2 + HAPI FHIR R5 containers with synthetic data | `docker-compose.eval.yml`; loader | Retires A5; trigger T1 applies if it fails |
| 1.6 | Submit ethics application with the Appendix E instrument | Submission reference | Retires the O7 dependency as early as possible |
| 1.7 | Confirm institutional parameters with supervisor | Answers to the supervisor review questionnaire | Front matter, word count, format, citation style |

---

## 5. Where this plan is under pressure

Stated plainly, so that the supervisor can see the risk rather than infer it.

**Phase 6 (build) is compressed from 6 weeks to 3.** Eight architecture components and one new write path in three weeks is the plan's principal risk. Two things reduce it. First, the interception mechanism appears to exist in the pinned framework: `mcp` 1.29.0 routes every tool call through a single `ToolManager.call_tool` path behind one dispatch handler, so mediation should not require modifying any of the 61 tools (requirement FR-01). Second, `FastMCP` already accepts a `token_verifier` and `AuthSettings`, so component ① is closer to configuration than to construction. **Both need to be confirmed by experiment in Week 4, not assumed.**

**Phase 7 (evaluation) is compressed from 4 weeks to 2.** The volume is substantial: ≥30 scenarios × ≥3 runs × 2 versions is ≥180 executions, plus ≥100 paired latency invocations across 5 tiers, plus ≥40 legitimate operations. This is only achievable if the suites are executable code run by a harness rather than manual procedures — which is why Week 3 authors them as pytest targets, not as prose.

**Phase 8 (expert assessment) is gated by a process outside the plan.** If ethics turnaround exceeds roughly four weeks, O7 cannot be delivered regardless of effort. Trigger T2 applies.

**Chapter 2 depends on a search that has not started.** Five weeks of parallel work is adequate for a focused review but leaves no margin. Trigger T7 applies.

**The most dangerous failure mode, named in `12-EXAMINER-REVIEW.md` Part 5, is that implementation consumes the available time and evaluation is compressed into the final fortnight.** The mitigation is structural and is built into this plan: the suites exist from Week 3 and are run against v0 from that point, so Chapter 7 accumulates as a by-product of building rather than starting after the build ends.

---

## 6. Effort assumptions

| Parameter | Value |
|---|---|
| Weeks available | 10 |
| Assumed weekly hours | **[To Be Verified]** |
| Implied total hours | **[To Be Verified]** |
| Nominal hours for 12 credits | **[To Be Verified]** |
| Slack in the plan | Approximately zero. There is no recovery week |

The absence of slack is why §4 of `01-SCOPE-AND-FEASIBILITY.md` pre-designates what is relinquished and when.

---

## 7. Review points with supervisor

Proposed, subject to the supervisor's availability.

| # | When | Purpose | Material |
|---|---|---|---|
| R1 | Week 1 | Scope sign-off; institutional parameters; ethics route | This plan; scope document; supervisor review questionnaire |
| R2 | Week 3 | Review the frozen evaluation suites before the build begins | Appendices C and D; evaluation and test plan |
| R3 | Week 6 | Implementation review; confirm which components landed | Implementation and progress document |
| R4 | Week 8 | Results review before interpretation is written | Populated Chapter 7 tables |
| R5 | Week 10 | Presentation rehearsal | Deck; manuscript |
