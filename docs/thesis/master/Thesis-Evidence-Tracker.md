# Thesis Evidence Tracker

**Purpose.** Maps every section of the master thesis report to the evidence that supports it, so that the report stays accurate as the project progresses. Updated whenever `Thesis-Final-Report-Master.docx` is revised.

**Last updated:** September 21, 2026
**Status key:** Complete · In Progress · Missing · To Be Verified · To Be Collected

---

## Summary

| Status | Count |
|---|---:|
| Complete | 19 |
| In Progress | 0 |
| Missing | 21 |
| To Be Verified | 9 |
| To Be Collected | 24 |

The distribution reflects the project's actual position: the design work is evidenced and the execution work is not.

---

## Preliminary pages

| Thesis Section | Evidence Available | Source/File | Status | Action Required |
|---|---|---|---|---|
| Title page | Title, subtitle, candidate name | `00-FRONT-MATTER.md` | To Be Verified | Supervisor, institution, department, degree title, submission date |
| Declaration | None | — | Missing | Obtain institutional wording; confirm whether an AI-use disclosure is required |
| Approval / certification | None | — | Missing | Obtain institutional form; no names or signatures to be entered until real |
| Acknowledgments | None | — | Missing | Candidate to write |
| Abstract | Draft with results sentences held as placeholders | `00-FRONT-MATTER.md` | In Progress | Rewrite results sentences after Chapter 7 is populated |
| Keywords | Complete | `00-FRONT-MATTER.md` | Complete | — |
| Table of contents | Generated automatically | DOCX field | Complete | Update field in Word before each share |
| List of figures | 23 figures listed; 2 drafted in text, 21 to draw | `00-FRONT-MATTER.md` | In Progress | Render all figures (Week 3) |
| List of tables | 35 tables listed with status | `00-FRONT-MATTER.md` | Complete | — |
| Abbreviations | Complete | `00-FRONT-MATTER.md` | Complete | — |

## Chapter 1 — Introduction

| Thesis Section | Evidence Available | Source/File | Status | Action Required |
|---|---|---|---|---|
| Background | Written | `01-INTRODUCTION.md` §1.1–1.3 | Complete | — |
| Problem statement | Written; grounded in the inspectable artifact | §1.4, §1.6 | Complete | — |
| Research gap | Written, but provisional until the literature search runs | §1.5 | In Progress | Restate in the form the evidence supports after Chapter 2 |
| Research questions | RQ1–RQ6 defined | §1.7 | Complete | — |
| Objectives | General objective and O1–O7 | §1.8 | Complete | — |
| Scope and delimitations | Written | §1.9 | To Be Verified | Decide whether detection and response is designed or excluded (SD-06) |
| Significance | Written | §1.10 | Complete | — |
| Limitations | Written | §1.11 | Complete | — |

## Chapter 2 — Literature Review

| Thesis Section | Evidence Available | Source/File | Status | Action Required |
|---|---|---|---|---|
| Review structure and protocol | Search protocol designed | `02-LITERATURE-REVIEW.md` §2.1 | Complete | — |
| Interoperability literature | None retrieved | — | Missing | Execute search (Weeks 2–6) |
| FHIR / DHIS2 literature | None retrieved | — | Missing | Execute search |
| MCP and agent-mediation security | None retrieved | — | **Missing — highest priority** | Search first; determines whether the contribution positioning holds |
| LLMs in healthcare | None retrieved | — | Missing | Execute search |
| Prompt injection research | None retrieved | — | Missing | Execute search |
| Health-sector cybersecurity | None retrieved | — | Missing | Execute search |
| Frameworks and standards | Named primaries verified | `10-REFERENCES.md` | Complete | Confirm version identifiers |
| Gap analysis | Written, provisional | §2.8 | In Progress | Restate after search |
| PRISMA flow | None | — | Missing | Produce during search; Appendix B |

## Chapter 3 — Research Methodology

| Thesis Section | Evidence Available | Source/File | Status | Action Required |
|---|---|---|---|---|
| Research paradigm and design | Written; DSR justified against alternatives | `03-METHODOLOGY.md` §3.1–3.2 | Complete | — |
| Baseline and treatment design | Written; baseline verified | §3.4; Appendix H | Complete | Tag v0 to make the freeze real |
| Research phases | Nine phases with estimates | §3.5 | To Be Verified | Reconcile with the ten-week plan actually being followed |
| Evaluation methodology | Instruments, criteria, FEDS positioning | §3.6 | Complete | — |
| Controls against circularity | Three controls specified | §3.6.3 | In Progress | Independent reviewer not yet identified |
| Participants / sampling | Expert panel design only (O7) | Appendix A | To Be Collected | Requires ethics approval; no participants approached |
| Questionnaire methodology | Instrument drafted; analysis procedure fixed in advance | `Thesis-Questionnaire.docx` | Complete (design) | Ethics approval before use |
| Ethics | Position written; no approval obtained | §3.8 | Missing | Submit application (Week 1) |
| Data analysis methods | Specified for each instrument | §3.6.4; evaluation plan | Complete | — |
| Methodological limitations | Written | §3.9, §8.6 | Complete | — |

## Chapter 4 — Requirements and Threat Analysis

| Thesis Section | Evidence Available | Source/File | Status | Action Required |
|---|---|---|---|---|
| System actors | Table 4.1 | `04-…` §4.2 | Complete | — |
| Functional requirements | FR-01 to FR-10 | §4.3 | In Progress | Complete catalog with traceability (Appendix C) |
| Security requirements | SR-01 to SR-16 | §4.5 | Complete | — |
| Privacy and governance requirements | PR / GR series | §4.6 | Complete | — |
| Risk scoring rubric | Fixed before scoring | §4.7.2 | Complete | — |
| Threat register | 12 of at least 20 threats drafted | §4.7.3 | In Progress | Complete to 20+ (Week 2) |
| Tool risk tiers | All 61 tools classified | §4.8; Appendix H | Complete | Correct T3 count from 5 to 4 for v0 |
| Analysis of the existing implementation | Verified by source inspection | §4.4; Appendix H | Complete | — |

## Chapter 5 — Proposed Architecture

| Thesis Section | Evidence Available | Source/File | Status | Action Required |
|---|---|---|---|---|
| Reference architecture | Eight components specified; ASCII figure drafted | `05-…` §5.2 | Complete (design) | Render Figure 5.1 |
| Trust boundaries | Three boundaries specified | §5.4 | Complete (design) | Render Figure 5.2 |
| Authorization model | Four dimensions specified | §5.5 | Complete (design) | Move the purpose-declaration limitation here from §8.6 (SD-05 group) |
| Identity propagation | Specified; backend limitation stated | §5.6 | To Be Verified | Confirm what the protocol permits (Week 4) |
| Response gate | Specified | §5.7 | To Be Verified | Claim depends on whether provenance tagging is enforceable |
| Approval gate | Specified | §5.8 | Complete (design) | — |
| Audit design | Table 5.4 field list | §5.9 | Complete (design) | — |
| Control-to-framework mapping | Table 5.2 | §5.10 | Complete | — |

## Chapter 6 — Prototype Implementation

| Thesis Section | Evidence Available | Source/File | Status | Action Required |
|---|---|---|---|---|
| Technology stack | Verified | `06-…` §6.1; `pyproject.toml` | Complete | — |
| Baseline architecture (v0) | Source tree verified | `src/digital_health_mcp/` | Complete | — |
| Tool inventory | 61 tools verified by inspection | Appendix H §H.3 | Complete | — |
| Resources and prompts | 5 resources, 7 prompts verified | Appendix H §H.4 | Complete | Correct "4 and 6" in §6.3 |
| Baseline security controls | Verified by reading source | Appendix H §H.6 | Complete | — |
| Baseline gap analysis | Verified by search, output recorded | Appendix H §H.5 | Complete | — |
| Governance layer (v1) | **Not built — 0 of 8 components** | — | Missing | Implement (Weeks 4–6) |
| Interception mechanism | Preliminary reading of `mcp` 1.29.0 API | Implementation progress doc §3 | To Be Verified | Confirm by experiment; material finding for RQ3 if absent |
| DHIS2 write path (UC-D) | Not built | — | Missing | Implement (Week 6) |
| Specification-limitation register | Empty | Table 6.4 | To Be Collected | Populate during implementation |
| Test suite | 69 tests passing; lint clean | `tests/`; CI | Complete | Add governance tests |
| Deployment | Dockerfile, non-root, HTTP/stdio transports | `Dockerfile`, `server.py` | Complete | — |

## Chapter 7 — Evaluation and Results

| Thesis Section | Evidence Available | Source/File | Status | Action Required |
|---|---|---|---|---|
| Execution record | None | §7.1 | To Be Collected | Complete before reporting any result |
| Adversarial scenario catalog | Structure complete; scenarios not authored | §7.2.1 | To Be Collected | Author and freeze (Week 3) |
| Security results v0 vs v1 | **None** | Table 7.2 | To Be Collected | Execute (Week 7) |
| Failure analysis | None | §7.2.3 | To Be Collected | — |
| Independent adversarial review | None; reviewer not identified | §7.2.4 | Missing | Supervisor to suggest a reviewer |
| Latency results | **None** | Tables 7.3, 7.3b | To Be Collected | Execute (Week 8) |
| False-positive results | **None** | Table 7.4 | To Be Collected | Execute (Week 8) |
| Clinical materiality of degradations | None; clinician not identified | §7.4.2 | Missing | Supervisor to suggest a clinician |
| Coverage results | **None** | Table 7.5 | To Be Collected | Execute (Week 8) |
| Audit completeness | **None** | Table 7.6 | To Be Collected | Execute (Week 8) |
| Use-case demonstration | None | §7.7 | To Be Collected | Execute (Week 7–8) |
| Expert assessment | Instrument drafted; no responses | §7.8; Appendix A | To Be Collected | Gated by ethics approval |
| Test environment specification | Not provisioned | §7.1 | Missing | Provision (Week 1) |

## Chapters 8 and 9 — Discussion, Conclusion

| Thesis Section | Evidence Available | Source/File | Status | Action Required |
|---|---|---|---|---|
| Interpretation against RQs | Conditional draft | `08-…` | In Progress | Rewrite against actual results (Week 9) |
| Comparison with existing approaches | Table 8.2 written | `08-…` §8.4 | Complete | Confirm against Chapter 2 findings |
| Unexpected finding (§8.2.2) | Grounded in verified baseline | Appendix H | Complete | — |
| Limitations | Written and candid | §8.6 | Complete | — |
| Answers to research questions | Conditional | `09-…` | Missing | Cannot be written before Chapter 7 |
| Contributions | Written | §9.3 | To Be Verified | C1–C5 claims depend on results and literature |
| Future work | Written | §9.6 | Complete | — |

## References and appendices

| Thesis Section | Evidence Available | Source/File | Status | Action Required |
|---|---|---|---|---|
| Methodology primaries | 6 sources, verified existence | `10-REFERENCES.md` | To Be Verified | Confirm volume, issue, page ranges |
| Security foundations | 3 sources | `10-REFERENCES.md` | To Be Verified | Confirm page ranges |
| Standards and frameworks | 7 sources | `10-REFERENCES.md` | To Be Verified | Confirm DOIs and designations |
| Health interoperability standards | 4 sources, all requiring version identifiers | `10-REFERENCES.md` | To Be Verified | Cite exact versions with access dates |
| MCP specification | Site-level citation only | `10-REFERENCES.md` | **To Be Verified** | Cite the exact revision the thesis builds against |
| Legal instruments | 5 sources | `10-REFERENCES.md` | To Be Verified | Obtain official Nepali texts |
| Peer-reviewed empirical literature | **None** | — | Missing | Execute the search; 70–110 sources estimated |
| Appendix A — questionnaire | Complete draft | `Thesis-Questionnaire.docx` | Complete | Ethics approval before use |
| Appendix H — baseline verification | Complete, reproducible | `appendices/APPENDIX-H-…` | Complete | Add tag reference after tagging |
| Appendices B–G, I–M | Not produced | — | To Be Collected | Produced by the research as it executes |

---

## Evidence integrity rules

1. No cell in this tracker is marked Complete unless a named file or a reproducible command supports it.
2. Nothing marked To Be Collected is written into the report as an estimate, projection, or expectation.
3. When evidence arrives, this tracker is updated in the same session as the report, so the two cannot diverge.
4. Every number in the report must be traceable to a file in `eval/results/` once evaluation begins.
