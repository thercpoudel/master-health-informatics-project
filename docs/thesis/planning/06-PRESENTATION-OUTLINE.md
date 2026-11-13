# Thesis Presentation Outline

**Candidate:** RC Poudel
**Prepared:** September 21, 2026
**Target:** Presentation by end of November 2026
**Assumed format:** 20 minutes plus questions — **[To Be Verified — decision SD-21]**
**Status:** Structure only. Slides containing results cannot be built until Week 9.

---

## 1. Design principle

The presentation has one job: to show that a real problem was identified in a real system, that something was built to address it, and that it was tested in a way capable of producing an unfavorable answer.

Two consequences follow for the structure.

**The baseline is the strongest asset and appears early.** Most design-science presentations show an artifact and assert that it works. This one can show a real system, built in good faith, that a reader can inspect, and demonstrate what it lacks. That provenance is what makes the comparison meaningful, and it should be stated plainly rather than buried.

**Results get the largest share of time.** The design is the intellectual contribution, but the evidence is what the examiners are there to test. Approximately 8 of 20 minutes belong to Chapter 7.

---

## 2. Time allocation

| Section | Slides | Minutes |
|---|---:|---:|
| 1. Problem | 3 | 4 |
| 2. Research questions and approach | 2 | 2 |
| 3. Baseline artifact | 2 | 2 |
| 4. Architecture | 4 | 4 |
| 5. **Evaluation and results** | 5 | 6 |
| 6. Contributions and limitations | 2 | 2 |
| **Total** | **18** | **20** |

---

## 3. Slide-by-slide outline

### Section 1 — Problem (4 min)

**S1. Title.** Title, name, program, supervisor, date.

**S2. What changed.** MCP made connecting an LLM to a health system nearly free — 61 tools across DHIS2, FHIR R5 and a national terminology service, one developer, about 4,000 lines of Python. The security model did not follow. *Source: §1.1, Appendix H.*

**S3. Four properties lost at the agent boundary.** Authorization collapses to one principal; least privilege is not expressible; disclosure is unbounded by the task; the audit chain breaks semantically. *Figure 1.2.*

**S4. Why conventional API security does not answer this.** One table: a conventional client's behavior is fixed at development time and reviewable; an agent's is determined at runtime by text — including text it retrieves from the clinical record. **The clinical record is itself an injection surface.** *Table 1.1. This is the strongest argument in the thesis; do not rush it.*

### Section 2 — Questions and approach (2 min)

**S5. Research questions.** RQ1–RQ6 on one slide, grouped: threat (RQ1), design (RQ2), enforceability (RQ3), effectiveness (RQ4), cost (RQ5), generalization (RQ6).

**S6. Design Science Research, with a real baseline.** v0 frozen and tagged; v1 = v0 + governance layer; one evaluation suite, **authored and frozen before the layer was built**. Say the freeze date aloud. *Figure 3.2.*

### Section 3 — Baseline (2 min)

**S7. What v0 is.** Three connectors, 61 tools, 69 passing tests, SSRF hardening, non-root container, credentials handled correctly. *A competent system, not a strawman.*

**S8. What v0 lacks — shown, not asserted.** The verification output: `policy 0 · audit 0 · identity 0 · consent 0 · minimization 0`. One logger in the entire codebase, and it reports HTTP retries. *Appendix H.5.*

> **Delivery note.** The point to make here is the finding in §8.2.2: a security-attentive author still built none of these controls, because the ecosystem's prevailing definition of "MCP server security" is transport security, credential hygiene and input validation. That is evidence, and it was not planned.

### Section 4 — Architecture (4 min)

**S9. Reference architecture.** The eight components across three trust boundaries. *Figure 5.1.*

**S10. Risk tiering over the real tool surface.** Probe 6 · T0 37 · T1 10 · T2 7 · T3 4. Derivable by inspection of any MCP server's inventory — which is what makes the approach transferable. *Table 4.8, corrected per Appendix H.3.1.*

**S11. The response gate.** The component comparable designs omit. Minimization has no other enforcement point, and injection has no earlier interception point. Structural defense, not lexical — no scanning for adversarial phrasing. *Figure 5.5.*

**S12. What the audit record captures that the backend cannot.** Acting human, agent, decision, rule invoked, declared purpose, and denials. *Table 5.4.*

### Section 5 — Evaluation and results (6 min)

**S13. How it was evaluated.** ≥30 adversarial scenarios across 7 classes; ≥40 legitimate operations; ≥100 paired latency invocations per tier; coverage assertion; audit comparison. Suite frozen before the build. **To Be Completed — confirm final counts.**

**S14. Security results, v0 versus v1.** *Figure 7.1.* **To Be Collected.**

**S15. What v1 failed to block.** **To Be Collected.**

> **Delivery note.** Do not skip this slide even if the results are good. Presenting failures with analysis is what distinguishes an evaluation from a demonstration, and the examiners will read it that way.

**S16. The cost.** Added latency by tier; false-positive and degradation rates. A control regime that blocks legitimate clinical work is not deployable however effective it is. **To Be Collected.**

**S17. What the protocol would not let us enforce.** The specification-limitation register — reported as a finding about MCP, not as an apology for the implementation. **To Be Collected.**

### Section 6 — Contributions and limitations (2 min)

**S18. Contributions and limitations, on one slide.** Threat characterization instantiated against a working system; a reference architecture positioned as exaptation; an open re-runnable evaluation suite; comparative evidence of effectiveness and cost; a specification-limitation register. And the limitations: artificial evaluation only; a single client and model version; purpose declared by the untrusted party; **To Be Completed** from §8.6.

---

## 4. Anticipated questions

Drawn from `12-EXAMINER-REVIEW.md`, which lists twenty and rates eleven as answerable now. Prepare one-slide backups for these.

| # | Question | Preparation |
|---|---|---|
| Q1 | "This is an API gateway with an audit log." | Concede the mechanism, defend the adaptation: a gateway authorizes a client whose behavior is fixed; this authorizes a caller whose instructions can be rewritten by the data it retrieves. *Backup slide.* |
| Q2 | "How do you know your baseline is representative rather than just bad?" | The MCP health-server survey, if executed. If not: state the inference is based on n=1 plus the ecosystem's documented framing, and name it as a limitation. **Weakest point — prepare carefully.** |
| Q3 | "Is your injection defense actually enforceable?" | Answer from the specification-limitation register. If tagging is advisory, say so and state the narrowed claim. **To Be Collected.** |
| Q4 | "What happens when the agent misbehaves and the gate permits it?" | Depends on decision SD-06. Either the designed-not-implemented detection component, or the explicit scope exclusion and its reason. |
| Q5 | "Your purpose dimension is declared by the untrusted party." | Narrowing-only mitigation bounds the damage; concede it does not defend against deliberate mis-declaration. |
| Q6 | "You built it, you broke it, you fixed it, you tested it." | Three controls: external threat taxonomies, suite frozen before build (name the tag date), independent adversarial review. |
| Q7 | "Three backends, and OCL contributes almost nothing." | OCL is the injection vector in UC-C, not a governance subject. 37 of 61 tools at T0 by design. |
| Q8 | "What is the clinical consequence of a false positive?" | The degradation classification. **To Be Collected.** |

---

## 5. Live demonstration

**Recommended if permitted (decision SD-23).** The single most effective demonstration is the indirect-injection scenario run against v0 and then v1: the same embedded instruction in a DHIS2 free-text remark, permitted in one and refused with a recorded reason in the other, with the audit record shown.

Requirements: pre-recorded as a fallback; synthetic data only; under 90 seconds.

---

## 6. Preparation schedule

| Week | Task |
|---|---|
| 8 | Confirm format, duration, audience (SD-21 to SD-23) |
| 9 | Build S1–S12 and S18; record the demonstration fallback |
| 10 | Build S13–S17 from actual results; full rehearsal; timed run-through; prepare backup slides |
