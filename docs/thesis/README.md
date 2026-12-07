# Thesis Package — Index and Status

**Design and Evaluation of an MCP-Based Governance Framework for Secure AI-Agent Access to Interoperable Digital Health Systems in Nepal**

Master of Health Informatics · RC Poudel · generated 8 September 2026

---

## Read this first

This is a **complete structural draft, not a submittable thesis.** The distinction matters and is maintained rigorously throughout.

**What is real:** the problem statement, the threat analysis, the architecture, and the evaluation design. All are grounded in the actual codebase (`src/digital_health_mcp/`, 61 tools verified by source inspection) and in `docs/USE-CASES-AND-USER-STORIES.md`.

**What does not exist:** the literature review evidence, the governance layer implementation, and every experimental result. These are marked, not filled.

**Nothing has been fabricated.** No invented citations, no invented results, no implementation claimed that was not built. Every gap carries an explicit marker. This is the constraint that most shapes the package, and it is deliberate: a plausible-looking fabricated citation or result is undetectable to a casual reader and fatal on examination.

---

## Files

| File | Contents | Status |
|---|---|---|
| `archive/PART-A-DIAGNOSIS.md` | Stage 1 — research diagnosis and advisory | Complete |
| `archive/STAGE-2-RESEARCH-FRAMEWORK.md` | Stage 2 — proposal-grade framework | Complete |
| `00-FRONT-MATTER.md` | Title, abstract, keywords, abbreviations, figure and table lists | Draft; abstract results sentences pending |
| `01-INTRODUCTION.md` | Background, problem, gap, RQs, objectives, scope, significance | **Substantive** |
| `02-LITERATURE-REVIEW.md` | Review structure, search protocol, frameworks, gap analysis | **Skeleton — needs Stage 3** |
| `03-METHODOLOGY.md` | DSR justification, baseline/treatment design, evaluation design, ethics | **Substantive** |
| `04-REQUIREMENTS-AND-THREAT-ANALYSIS.md` | Actors, requirements, threat register, tool risk tiers | **Substantive**; 20 of ≥20 threats drafted, 4 more anticipated |
| `05-PROPOSED-ARCHITECTURE.md` | Reference architecture, 8 components, trust boundaries, framework mapping | **Substantive** |
| `06-PROTOTYPE-IMPLEMENTATION.md` | v0 documented accurately; v1 specified as plan | **Split — baseline real, layer unbuilt** |
| `07-EVALUATION-AND-RESULTS.md` | Instruments, procedures, empty result tables | **Scaffolding only — no data** |
| `08-DISCUSSION.md` | Comparison, transferability, limitations | Conditional; §8.2 and §8.4 substantive |
| `09-CONCLUSION.md` | Contributions, implications, future work | Conditional |
| `10-REFERENCES.md` | Verified primaries only | **Empirical literature pending** |
| `11-APPENDICES.md` | A–J structure | Partial |
| `12-EXAMINER-REVIEW.md` | Adversarial self-review against the 20 examiner questions | **Complete — read this second** |

**Suggested reading order:** this file → `12-EXAMINER-REVIEW.md` → `01` → `05` → `03`.

---

## What is genuinely finished

- **The problem statement.** Grounded in an inspectable artefact rather than a hypothesis.
- **The threat register.** 20 threats, external taxonomies (STRIDE, OWASP LLM Top 10), scoring rubric defined before scoring.
- **The tool risk tiering.** T0–T3 over the real 61-tool inventory; derivable by inspection for any MCP server.
- **The architecture.** Eight components, three trust boundaries, every control traced to a requirement and a framework.
- **The evaluation design.** Frozen suite, genuine baseline, false-positive metric, pre-declared reporting rules, negative results pre-registered as reportable.
- **The examiner review.** 20 questions assessed; 10 attack lines identified with remedies.

## What must happen next, in order

1. **Freeze and tag v0** — `git tag -a v0-baseline`. Not recoverable if done later.
2. **Resolve the ethics determination** — gates Phase 6.
3. **Verify the test environment** — containerised DHIS2 + local HAPI. The only assumption whose failure forces redesign.
4. **Determine whether MCP provenance tagging is enforced or advisory** — a day's specification reading that determines what §5.7 may claim.
5. **Execute the literature review** — search MCP and agent-mediation security first.
6. **Survey published MCP health servers** — cheap, no ethics approval, converts the weakest inference in the thesis into evidence.
7. **Author and freeze the adversarial suite** — before implementation begins.
8. **Build the governance layer.**
9. **Evaluate.**

## Marker conventions

| Marker | Meaning |
|---|---|
| `[REQUIRES MY DATA]` | The candidate holds information not available here |
| `[REQUIRES EXPERIMENT]` | Awaits Phase 6–8 execution |
| `[REQUIRES STAGE 3]` | Awaits the literature search |
| `[SOURCE VERIFICATION REQUIRED]` | A citation exists but details need confirming against the source |
| `[REQUIRES UNIVERSITY APPROVAL]` | Ethics or regulatory dependency |

Before submission, **no marker should remain**. Their presence is the completion checklist.

## Unresolved from Stage 1

Still outstanding, and each is stated as an assumption (A1–A6) in `archive/STAGE-2-RESEARCH-FRAMEWORK.md` §0:

1. Ethics determination — was real patient data written to the public HAPI sandbox?
2. University thesis regulations — word limit, structure, style, deadline.
3. Supervisor position — is AAISM required? (recommendation: drop it)
4. Nepal legal instrument texts.
5. Test environment provisioning.
6. Access to the existing Keycloak/OIDC implementation — would move architecture component ① from designed to implemented.
