# Final Week Plan — Week 10

**Monday, November 23 to Sunday, November 29, 2026**
**Presentation: Monday, November 30, 2026**
**Candidate:** RC Poudel
**Purpose:** Day-by-day schedule to complete and submit the thesis and deliver the presentation

> **[To Be Verified — decision SD-01e.** This plan assumes the manuscript is submitted at the end of this week and the presentation follows on November 30. **If your institution requires submission several days or weeks before the defense, this entire week shifts earlier and Week 9 absorbs the difference.** Confirm this in Week 1, not in November. Variant B in §7 covers that case.**]**

---

## 1. What this week is, and is not

This week is **assembly, verification, and rehearsal**. It is not a week for new results, new analysis, or new writing of substance.

That constraint is deliberate and load-bearing. `12-EXAMINER-REVIEW.md` Part 5 names the most dangerous failure mode in this project: implementation consuming the available time and evaluation being compressed into the final fortnight, producing a thin Chapter 7 that cannot support Chapters 8 and 9. If experimental work is still running on Monday of this week, that failure has already occurred and the response is triage (§6), not compression.

**The single rule for the week:** nothing enters the manuscript this week that has not been produced and checked in a previous week. Assembly only.

---

## 2. Entry criteria — what must be true by Sunday, November 22

Check these on Sunday evening. Each unmet item routes to a triage rule in §6.

| # | Criterion | Met? | If not met |
|---|---|---|---|
| E1 | All measurements in `results/RESULTS-AND-FINDINGS-TEMPLATE.md` §2–§7 are populated from raw output | ☐ | **TR-1** |
| E2 | Chapter 7 written, including the failure analysis in §7.2.3 | ☐ | **TR-2** |
| E3 | Chapters 8 and 9 revised against actual results, not against expectations | ☐ | **TR-3** |
| E4 | Chapter 2 complete with the search executed and Appendix A populated | ☐ | **TR-4** |
| E5 | Specification-limitation register (Table 6.4, Appendix I) complete | ☐ | **TR-5** |
| E6 | All figures rendered — 23 listed in the front matter | ☐ | **TR-6** |
| E7 | Appendices B, C, D, F, G, H complete | ☐ | **TR-7** |
| E8 | Institutional parameters known: deadline, word count, format, citation style | ☐ | **Escalate to supervisor immediately** |
| E9 | Raw evaluation output committed to `eval/results/` | ☐ | **TR-1** |

**If four or more entry criteria are unmet, do not follow this plan.** Contact the supervisor on Sunday or Monday morning and agree either a reduced submission or a deferred date. A late, complete thesis is recoverable; an on-time, incoherent one is not.

---

## 3. Week at a glance

| Day | Focus | Hard output by end of day |
|---|---|---|
| **Mon 23** | Manuscript assembly and the integrity audit | Single assembled document; integrity audit complete |
| **Tue 24** | Front matter, abstract, references, appendices | Abstract written from real results; references verified |
| **Wed 25** | **Gate day** — completeness review and no-go decision | Go / no-go recorded; all gaps either closed or declared |
| **Thu 26** | Proofreading, conventions, formatting | Submission-format manuscript |
| **Fri 27** | **Submit.** Begin presentation build | Manuscript submitted; slides S1–S12, S18 drafted |
| **Sat 28** | Presentation build from real results; demo | Full deck; demonstration recorded |
| **Sun 29** | Rehearsal and question preparation | Two timed run-throughs; backup slides ready |
| **Mon 30** | **Presentation** | — |

**Estimated effort: 45–55 hours.** This is higher than the sustained weekly rate assumed elsewhere in the plan. It is the closing week, and the load is front-weighted so that Wednesday's gate still leaves time to react.

---

## 4. Day by day

### Monday, November 23 — Assembly and integrity audit (9–10 h)

The most important day of the week. The integrity audit is what protects everything the thesis has claimed about not fabricating.

| Block | Hours | Task | Output |
|---|---:|---|---|
| M1 | 2.0 | Assemble Chapters 00–09 plus appendices into one document in submission format | Single assembled manuscript |
| M2 | 1.0 | Transcribe all results from `results/RESULTS-AND-FINDINGS-TEMPLATE.md` into Chapter 7. Do not retype numbers — copy them | Chapter 7 populated |
| M3 | **2.5** | **Integrity audit.** See below | Audit record |
| M4 | 1.5 | Resolve every remaining marker: search the manuscript for `[REQUIRES`, `To Be`, `TBD`, `TODO`, `XXX`. Each is either resolved or converted into an explicit declared limitation | Zero unresolved markers |
| M5 | 1.5 | Verify cross-references: every "see §x.y" resolves; every figure and table referenced in text exists and is numbered correctly | Cross-reference check |
| M6 | 1.0 | Complete the deviation register in `03-EVALUATION-AND-TEST-PLAN.md` §11 | Deviation register |

**The integrity audit (M3), in detail.** For every number in Chapters 7, 8 and 9:

1. Trace it to a specific file in `eval/results/`. A number that cannot be traced to raw output is removed, not explained.
2. Confirm no scenario result is reported as a single verdict where runs disagreed. A 2-of-3 outcome must read as 2 of 3.
3. Confirm the phrase "the system is secure" appears nowhere in the manuscript.
4. Confirm every v1 failure has an entry in §7.2.3.
5. Confirm that if provenance tagging proved advisory rather than enforced, §5.7, the abstract, and §8.6 all reflect the narrowed claim — not just one of them.
6. Confirm the suite freeze date precedes the v1 first-commit date, and that both appear in §7.1.
7. Confirm Appendix E is either complete with an ethics reference, or removed with its absence explained in §1.9 and §8.6.

Record the audit as a short signed note. If an examiner asks whether the results were checked, the answer should be a document, not a recollection.

### Tuesday, November 24 — Front matter, abstract, references (8–9 h)

| Block | Hours | Task | Output |
|---|---:|---|---|
| T1 | **2.0** | **Write the abstract's results sentences from the actual findings.** These were left as placeholders precisely so they could not be pre-drafted | Final abstract |
| T2 | 1.0 | Complete front matter: institution, department, supervisor, submission date, declaration, AI-use disclosure if required | Front matter complete |
| T3 | 2.0 | Reference verification: every in-text citation appears in the list and vice versa; volume, issue and page numbers confirmed for the four methodology primaries flagged `[SOURCE VERIFICATION REQUIRED]` | Verified reference list |
| T4 | 1.0 | Final literature re-run for risk R-02 — re-search MCP and agentic-AI security, record the date, add anything material | Appendix A updated with re-run date |
| T5 | 1.5 | Finalize appendices; confirm Appendix H carries the `v0-baseline` tag reference | Appendices complete |
| T6 | 1.0 | Word count against the institutional limit; identify what would be cut if over | Word count recorded |

> **On T1.** Write the abstract last, from the results, in that order. Every temptation this week runs the other way — toward the abstract you imagined in September. The results sentences are the ones an examiner checks against Chapter 7 first.

### Wednesday, November 25 — Gate day (7–8 h)

No new writing. Review and decide.

| Block | Hours | Task | Output |
|---|---:|---|---|
| W1 | 2.0 | Read the full manuscript end to end, once, without editing. Note only what breaks | Defect list |
| W2 | 1.5 | Re-read `12-EXAMINER-REVIEW.md` against the finished manuscript. Which of the twenty questions are now answerable? Q15 — "what evidence supports the conclusions" — should have moved from *not answerable* to *answerable* | Updated question status |
| W3 | 1.5 | Verify the argument chain holds: do Chapters 8 and 9 claim only what Chapter 7 shows? Delete any claim the evidence does not carry | Corrected Chapters 8–9 |
| W4 | 1.0 | Fix defects from W1 | Corrected manuscript |
| W5 | 1.0 | **Go / no-go decision, recorded** | Decision record |

**The go / no-go decision.** Submit on Friday if, and only if: the integrity audit passed; Chapter 7 contains real results with failures analyzed; Chapters 8 and 9 claim nothing beyond that evidence; and no unresolved marker remains. If any of these fails, invoke §6 today — Wednesday — while there is still time to act. Not Friday.

### Thursday, November 26 — Proofreading and formatting (7–8 h)

| Block | Hours | Task | Output |
|---|---:|---|---|
| H1 | **2.0** | **Spelling convention pass (decision SD-18).** Chapters 1–12 use British spelling; the planning documents use US English. Apply one convention throughout. Check: *authorisation/authorization, minimisation/minimization, organisation/organization, analyse/analyze, behaviour/behavior* | Consistent manuscript |
| H2 | 2.0 | Full proofread — grammar, typography, table alignment, figure captions | Proofread manuscript |
| H3 | 1.5 | Formatting to institutional requirements: margins, line spacing, page numbering, heading styles, caption placement | Formatted manuscript |
| H4 | 1.0 | Figure quality check: legible at print size, readable in grayscale, every original figure marked as original work and every adapted figure crediting its source in the caption | Final figures |
| H5 | 1.0 | Similarity check if required by the institution; review any flagged passages | Similarity report |

### Friday, November 27 — Submit, then start the deck (8 h)

| Block | Hours | Task | Output |
|---|---:|---|---|
| F1 | 1.0 | Final read of front matter, abstract, and Chapter 9 — the three sections read first | — |
| F2 | 1.0 | Generate the submission artifact (PDF or as required); verify it renders correctly and completely | Submission file |
| F3 | 0.5 | **Repository final state:** tag `v1-final`; confirm `.env` is not committed; confirm raw results are committed; update the README | Tagged repository |
| F4 | **1.0** | **Submit.** Retain the confirmation | Submission receipt |
| F5 | 3.0 | Build presentation slides S1–S12 and S18 — everything not dependent on results | Partial deck |
| F6 | 1.5 | Record the demonstration fallback video: the indirect-injection scenario under v0 and v1, under 90 seconds, synthetic data only | Demo recording |

> Submit on Friday, not Sunday. A submission system that fails at 23:00 on a Sunday has no help desk.

### Saturday, November 28 — Presentation build (7 h)

| Block | Hours | Task | Output |
|---|---:|---|---|
| S1 | 3.0 | Build results slides S13–S17 from the actual figures and tables. **S15 — what v1 failed to block — is built, not skipped** | Results slides |
| S2 | 1.5 | Build backup slides for the eight anticipated questions in `06-PRESENTATION-OUTLINE.md` §4 | Backup deck |
| S3 | 1.0 | First timed run-through, alone. Record it and watch it back | Timing baseline |
| S4 | 1.5 | Cut to time. At 20 minutes, the usual overrun is the problem section — S2 to S4 — and the usual mistake is cutting the results to save it | Revised deck |

### Sunday, November 29 — Rehearsal (6 h)

| Block | Hours | Task | Output |
|---|---:|---|---|
| U1 | 1.5 | Second timed run-through, preferably to another person | — |
| U2 | 1.5 | Question practice, focused on the three weakest points: baseline representativeness (n = 1), whether the injection defense is enforceable or advisory, and the purpose declaration originating on the untrusted side | Prepared answers |
| U3 | 1.0 | Prepare the two-sentence answers that matter most: *what is the contribution*, and *what would you do differently* | — |
| U4 | 1.0 | Logistics: venue, projector and adapters, deck on two devices plus cloud, demo video offline, printed backup of key figures | Logistics checklist |
| U5 | 1.0 | Final read of the abstract, contributions, and limitations. Stop working | — |

**Stop at a fixed time on Sunday.** Rehearsing late the night before costs more in delivery than it gains in content.

### Monday, November 30 — Presentation

| Time | Task |
|---|---|
| Morning | Light re-read of the abstract and §9.1 contributions. No new preparation |
| −60 min | Arrive; test projector, adapters, and the demo |
| −15 min | Deck open on the title slide; water; phone off |
| — | **Present** |
| After | Record the questions asked and the answers given, while they are fresh — useful if revisions are required |

---

## 5. Hard gates

| Gate | When | Condition | If not met |
|---|---|---|---|
| **G1** | Mon 23, end of day | Integrity audit passed | Stop assembly. Fix the traceability problem before anything else |
| **G2** | Wed 25, end of day | Go / no-go recorded | If no-go, contact the supervisor the same day |
| **G3** | Fri 27, midday | Manuscript submitted | If not submitted, presentation preparation still proceeds — a defense with a late manuscript beats neither |
| **G4** | Sat 28, end of day | Deck complete including S15 | Reduce scope of the deck, not of the results section |

---

## 6. Triage rules if entry criteria are unmet

Pre-decided, so that Monday's decision is not made under pressure.

| # | Trigger | Response |
|---|---|---|
| **TR-1** | Measurements incomplete (E1, E9) | Report only the measurements that are complete. State explicitly in §7.1 which were not executed and why. **Do not estimate, interpolate, or project.** An incomplete evaluation honestly reported is defensible; an invented one is not |
| **TR-2** | Chapter 7 not written (E2) | Move Mon–Tue entirely to Chapter 7. Push assembly to Wed, gate to Thu, submission to Fri late. Presentation preparation compresses into Sat–Sun |
| **TR-3** | Chapters 8–9 not revised (E3) | Highest priority after Chapter 7. An unrevised Chapter 8 makes claims the results do not support, which is worse than a short one. Cut Chapter 8 to what the evidence carries |
| **TR-4** | Chapter 2 incomplete (E4) | Report the review as executed to the date reached. State the gap claim as provisional and re-verified only to that date, per the commitment in §4.2 of the research framework. Do not overstate coverage |
| **TR-5** | Specification-limitation register incomplete (E5) | Report the entries that exist. This is a headline RQ3 finding; partial is acceptable, fabricated is not |
| **TR-6** | Figures not rendered (E6) | Prioritize Figures 5.1, 7.1, 7.3. The remainder may be text-described with the omission noted |
| **TR-7** | Appendices incomplete (E7) | Priority order: H (baseline verification), C (scenarios), G (audit samples), F (policy), D (workload), B (requirements). H is non-negotiable — it is what lets an examiner verify the baseline claim |

**The rule behind all seven.** Every one of these permits a reduction in scope and none permits an invention. That is the same commitment the thesis has made since the first draft, and the final week is when it is under the most pressure and matters most.

---

## 7. Variant B — if submission is required before the defense

If the institution requires the manuscript days or weeks before November 30, the week restructures as follows. **Confirm which variant applies in Week 1.**

| Requirement | Restructure |
|---|---|
| Submit ~1 week before defense (by ~Nov 20) | Week 9 becomes assembly and submission; Week 10 becomes entirely presentation preparation and rehearsal. Chapter 7 must then be complete by **Nov 15**, moving every deadline one week earlier |
| Submit ~2 weeks before defense (by ~Nov 13) | Evaluation must complete by Nov 8 — the end of Week 7. Trigger T6 in `01-SCOPE-AND-FEASIBILITY.md` becomes likely, and the run count per scenario should be reduced deliberately at Week 7 rather than discovered as a shortfall at Week 9 |

---

## 8. Completion checklist

**Manuscript**

- [ ] Chapters 00–09 complete and assembled
- [ ] Abstract written from actual results
- [ ] All appendices complete, or absent with the absence explained
- [ ] Zero unresolved markers
- [ ] Every number traceable to raw output
- [ ] Every v1 failure analyzed
- [ ] Claims in Chapters 8–9 bounded by Chapter 7
- [ ] References verified both ways
- [ ] Spelling convention consistent
- [ ] Formatted to institutional requirements
- [ ] Word count within limit
- [ ] Declaration and AI-use disclosure complete

**Repository**

- [ ] `v0-baseline` tag on `fd58001`
- [ ] Suite freeze tag, with its date preceding the first v1 commit
- [ ] `v1-final` tag
- [ ] Raw evaluation output committed
- [ ] No credentials committed
- [ ] CI passing
- [ ] README updated

**Presentation**

- [ ] Deck complete, including the failure slide
- [ ] Backup slides for the eight anticipated questions
- [ ] Demonstration recorded as a fallback
- [ ] Two timed run-throughs completed
- [ ] Deck on two devices plus cloud
- [ ] Logistics confirmed
