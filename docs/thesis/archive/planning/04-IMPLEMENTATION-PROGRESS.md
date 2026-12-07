# Implementation and Progress Document

**Candidate:** RC Poudel
**Opened:** September 21, 2026
**Status:** Living document — updated at the end of each working week

**Purpose.** A single current statement of what is built, what is not, and what was learned while building. It serves three audiences: the supervisor at review points R3 and R4, Chapter 6 when it is finalized, and the specification-limitation register, which must be recorded as encountered rather than reconstructed afterwards.

---

## 1. Current status summary

**As of September 21, 2026 (Week 0 — before implementation begins):**

| Item | Status |
|---|---|
| Baseline (v0) | **Complete and verified.** Commit `fd58001`; 61 tools; 69 tests passing; lint clean. See Appendix H |
| Governance layer (v1) | **Not started.** 0 of 8 components |
| Evaluation harness | **Not started** |
| Test environment | **Not provisioned** |
| Overall | Baseline artifact complete; treatment artifact not begun |

---

## 2. Component status

Tracked against `05-PROPOSED-ARCHITECTURE.md` Table 5.1 and `06-PROTOTYPE-IMPLEMENTATION.md` Table 6.3.

| # | Component | v0 | Target | Status | Week | Notes |
|---|---|---|---|---|---|---|
| ① | Identity layer | Absent | OIDC resource server; JWKS validation | Not started | 4 | `FastMCP` accepts `token_verifier` and `AuthSettings` in mcp 1.29.0 — **to be confirmed by experiment** |
| ② | Policy decision point | Absent | Declarative policy; fail-closed | Not started | 4 | |
| ③ | Request gate | Partial — argument pattern validation | Full PEP with scope binding | Not started | 4 | v0 has `require_safe_segment()` in all three clients |
| ④ | Approval gate | Absent | Suspension and recorded assent | Not started | 6 | Feasibility depends on whether the protocol permits out-of-band suspension |
| ⑤ | Credential broker | Partial — one static credential per connector | Scoped service account; token exchange where supported | Not started | 5 | |
| ⑥ | Connectors | **Complete** | Unchanged | **Complete** | — | 61 tools; must not require modification (FR-01) |
| ⑦ | Response gate | Absent | Minimization, redaction, provenance, volume cap | Not started | 5 | |
| ⑧ | Audit sink | Absent | Append-only; permits and denials | Not started | 5 | |
| — | Read-only mode (FR-10) | Absent | Config flag disabling T3 | Not started | 4 | Lowest-cost real control available |
| — | DHIS2 write path (UC-D) | Absent by design | One narrow validated stage write | Not started | 6 | Largest single item of new engineering |

**Progress: 1 of 8 components complete (⑥), 2 partial (③, ⑤).**

---

## 3. Interception strategy

Requirement FR-01 states that mediation must not require rewriting 61 tool implementations, and SR-03 requires that no tool be able to bypass enforcement by omission. Both demand a **single structural interception point**.

**Preliminary finding, to be confirmed by experiment in Week 4.** In the pinned framework version (`mcp` 1.29.0), every tool invocation appears to route through one path: the `FastMCP` instance dispatches to `ToolManager.call_tool(name, arguments, context, convert_result)` behind a single registered handler on the underlying low-level server. If confirmed, wrapping that path mediates all 61 tools without touching any tool body.

**What must be verified, not assumed:**

1. That no registration path bypasses the wrapped dispatch.
2. That the wrapper receives sufficient context to identify the acting user.
3. That the same interception holds for both stdio and streamable-HTTP transports.

**If no single interception point exists, this is a material finding for RQ3** and belongs in the specification-limitation register — not in a workaround narrated as success.

---

## 4. Specification-limitation register

Recorded **as encountered**. This is a headline finding for RQ3 and contribution C5.

| ID | Control required | Requirement | Limitation encountered | Workaround | Residual gap | Date |
|---|---|---|---|---|---|---|
| To Be Collected | | | | | | |

**Open questions to resolve in Week 4, before building toward claims that may not be supportable:**

| # | Question | Consequence if unfavorable |
|---|---|---|
| 1 | Can acting-user identity be propagated distinctly from client identity? | §5.6 weakens; scope enforcement moves wholly to the layer |
| 2 | Can tool visibility be filtered per acting user at discovery time? | All tools are advertised to every session; least privilege becomes enforcement-only, not discovery-time |
| 3 | Can an invocation be suspended pending out-of-band human assent? | Component ④ must be implemented outside the protocol, or deferred |
| 4 | **Is provenance metadata on responses enforceable or advisory?** | **If advisory, the injection defense depends on client cooperation. §5.7 must be rewritten to claim only what it delivers, and the abstract adjusted** |

---

## 5. Test status

| Suite | Count | Status |
|---|---:|---|
| v0 configuration and client tests | 69 | Passing |
| Governance component unit tests | — | Not started |
| Coverage assertion test (FR-01, SR-03) | — | Not started |
| Fail-closed tests (SR-14) | — | Not started |
| Adversarial suite as executable target | — | Not started |
| Integration tests against containerized backends | — | Not started |

**Constraint:** the 69 existing tests must continue to pass throughout. A governance layer that breaks the baseline's own tests is not a controlled comparison.

---

## 6. Known defects and corrections pending

Identified during baseline verification. None affects the research argument; all affect the manuscript's accuracy or the repository's credibility.

| # | Item | Location | Action | Status |
|---|---|---|---|---|
| 1 | CI triggers on `main`; branch is `master` — CI has never run on push | `.github/workflows/ci.yml` | Change to `master` | Open |
| 2 | `docs/` untracked — the thesis is outside version control | repository | Commit | Open |
| 3 | No git tags — v0 not frozen | repository | Tag `v0-baseline` at `fd58001` | Open |
| 4 | "4 resources and 6 prompts" — actual is 5 and 7 | `06-…` §6.3; `03-…` §3.4.1 | Correct both | Open |
| 5 | Table 4.8 lists T3 as 5 tools, including one that does not exist in v0 | `04-…` §4.8 | Clarify as a v1 target | Open |
| 6 | `LICENSE` is empty while `pyproject.toml` declares MIT | `LICENSE` | Populate | Open |
| 7 | README Roadmap / Contributing / License sections empty | `README.md` | Complete or remove | Open |
| 8 | Mixed US/British spelling across the package | all documents | Choose one convention | Open — decision SD-18 |
| 9 | `_search_concepts` fetches `limit × 4` then filters client-side by source | `terminology/tools/semantic.py:60` | Use OCL's source query parameter | Open — low priority |

---

## 7. Weekly log

One entry per week. Record what was built, what was learned, and what changed in the plan.

### Week 0 — September 21, 2026

Baseline verified and documented (Appendix H). Planning documents created. Scope confirmed at full extent with pre-designated contingency triggers. No code written.

### Week 1 — September 28, 2026

To Be Completed.
