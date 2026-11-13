# Examiner-Style Critical Review

*Written adversarially, as a strict external examiner reading the manuscript as it currently stands. The purpose is to find what would be attacked in a viva, not to praise the work.*

---

## Part 1 — The twenty questions (§33)

Assessed as: **Answerable now** · **Answerable after evaluation** · **Not currently answerable**.

| # | Question | Status | Where | Assessment |
|---|---|---|---|---|
| 1 | Exact research problem? | ✅ Now | §1.6 | Strong. Grounded in an inspectable artefact, not a hypothetical |
| 2 | Research gap? | ⚠️ Now, provisionally | §2.8.2 | **Weakest element.** Provisional until the search executes. Currently an argument, not a finding |
| 3 | What is novel? | ✅ Now | §2.8.3, §9.3 | Positioned as exaptation. Modest and defensible — but see Part 2, Q1 |
| 4 | Why MCP? | ✅ Now | §1.3 | It is the emerging standard and the artefact uses it. Adequate |
| 5 | Why FHIR? | ✅ Now | §2.2.3 | Clinical data standard; provides the disclosure problem's clearest instance in `$everything` |
| 6 | Why DHIS2? | ✅ Now | §2.2.2 | National HMIS in 80+ countries; supplies the org-unit scoping that agent mediation destroys |
| 7 | Why can't existing APIs solve it? | ✅ Now | §1.4.5, §8.4.1 | Table 1.1 and the SMART comparison. **This is the strongest section of the thesis** |
| 8 | Security contribution? | ⚠️ After eval | §5.7, §9.3 | Response gate and structural separation. Claim rests on Ch. 7 |
| 9 | Why is AI-agent security different? | ✅ Now | §1.4.5, §8.2.1 | Intent rewritable by received data. Well argued |
| 10 | How is prompt injection addressed? | ⚠️ After eval | §5.7.2 | Structural, not lexical — correct approach. **Effectiveness unproven, and §6.7 flags it may depend on client cooperation** |
| 11 | How is least privilege implemented? | ⚠️ After eval | §4.8, §5.5 | Tiering plus scoped credentials. Design sound |
| 12 | How is PHI protected? | ⚠️ After eval | §5.7.1 | Response-gate minimisation. Depends on profile quality — a clinical question, not an engineering one |
| 13 | How is authorisation enforced? | ⚠️ After eval | §5.5 | Four-dimensional; PDP/PEP separated; fails closed |
| 14 | How is it evaluated? | ✅ Now | Ch. 3, Ch. 7 | **Genuinely strong.** Frozen suite, real baseline, false-positive metric |
| 15 | What evidence supports the conclusions? | ❌ Not yet | Ch. 7 | **No evidence exists. This is the central deficiency** |
| 16 | Limitations? | ✅ Now | §1.11, §8.6 | Unusually candid. Declares the purpose-declaration weakness and possible advisory tagging |
| 17 | Generalise beyond DHIS2? | ✅ Now | §8.5 | Structural condition stated with its failure case |
| 18 | If the agent behaves incorrectly? | ⚠️ Partial | §5.8, §5.9 | Approval gate and audit. **Detection and response are not designed** — see Part 2, Q4 |
| 19 | Can it write? | ✅ Now | §3.7, §6.6.6 | Yes, one narrow validated path, approval-gated |
| 20 | What requires human approval? | ✅ Now | §5.3, §5.8 | All T3; bulk T2; cross-patient |

**Score: 11 answerable now, 8 after evaluation, 1 not answerable.** The single unanswerable question is Q15, and it is the one that matters most.

---

## Part 2 — Where I would attack

### Q1. "Your contribution is a gateway with a log."

Anticipated and answered (§2.8.3, §8.4), and the answer is good. **But it is currently an argument, not a finding.** Until the literature review demonstrates that no one has built this, exaptation positioning is a claim about the literature made without having read it.

**Severity: high. Remedy: execute Stage 3, searching MCP and agent-mediation security first.**

### Q2. "How do you know the baseline is representative rather than just bad?"

The thesis generalises from one implementation to a claimed ecosystem-wide framing problem (§8.2.2). That inference is doing significant work and rests on n=1 plus the author's introspection about why he built it that way.

**Severity: high. Remedy: the structured survey of published MCP health servers (§9.6, item 4). This is cheap, needs no ethics approval, and converts the load-bearing claim from anecdote to evidence. I would do this before implementation, not list it as future work.**

### Q3. "Your injection defence may not be enforceable."

§6.7 concedes that if provenance tagging is advisory rather than protocol-enforced, the defence depends on client cooperation. That would narrow the strongest claim in the thesis to *protection against induced misbehaviour by a cooperating client* — which is a much weaker proposition and is not what §5.7 currently implies.

**Severity: high. Remedy: determine this in Phase 1, from the specification, before building. If tagging is advisory, §5.7 must be rewritten to claim what it actually delivers, and the abstract adjusted.**

### Q4. "What happens when the agent misbehaves and the gate permits it?"

The architecture prevents and records. It does not **detect, alert, or respond**. There is no anomaly detection, no rate-based suspension, no revocation path, no incident response. §5.9's audit is written for retrospective accountability, not for detection.

For a non-deterministic actor this is a real omission — prevention alone is a strong assumption.

**Severity: medium. Remedy: either add detection and response as a designed (not implemented) component in Ch. 5, or state explicitly in §1.9 that detection and response are out of scope and why. Currently it is neither designed nor excluded, which reads as an oversight.**

### Q5. "Your purpose dimension is declared by the untrusted party."

Conceded (§8.6). The narrowing-only mitigation is sound and does bound the damage. But minimisation — the thesis's distinctive privacy contribution — is evaluated against a purpose the adversary supplies. An attacker declares a broad purpose and receives broad data, within the user's authority.

**Severity: medium. Remedy: the honest position is that minimisation protects against over-disclosure by a cooperating agent and against scope violation by any agent, but not against a deliberately mis-declaring one. Say that in §5.5, not only in §8.6.**

### Q6. "Chapter 2 is a skeleton."

Self-evident and self-declared. The chapter is intellectually structured and empirically empty.

**Severity: critical for submission; appropriate for current stage.**

### Q7. "You built it, you broke it, you fixed it, you tested it."

§3.6.3's three controls — external taxonomies, frozen suite, independent review — are better than most DSR theses manage. But the independent reviewer is unidentified, and if that step is dropped under time pressure the circularity argument weakens considerably.

**Severity: medium. Remedy: identify the reviewer now and secure the commitment.**

### Q8. "Your risk scoring is qualitative."

Defended in §4.7.2 as deliberate, on the grounds that numeric scores imply unwarranted precision. **I accept this defence** — it is more honest than the usual fabricated 1–5 multiplication — but expect to argue it. Have the argument ready.

**Severity: low.**

### Q9. "Three backends, and one contributes almost nothing."

OCL is 37 of 61 tools and tier T0 throughout: public, read-only, no personal data. §8.5 concedes it gains little from the authorisation machinery. An examiner may reasonably ask whether it inflates the apparent scope.

**Severity: low. Remedy: the justification — that OCL is the injection vector in UC-C rather than a governance subject — is stated in §4.8 and should be made more prominent, ideally in §1.9.**

### Q10. "What is the clinical consequence of a false positive?"

§7.4.2 distinguishes blocked from degraded and notes that silent degradation is more dangerous. Good. But no clinical severity assessment is planned: a briefing missing a consent flag is categorically different from one missing a weight measurement.

**Severity: medium. Remedy: have a clinician classify the degradation cases by clinical materiality. Modest effort, and it materially strengthens the safety argument.**

---

## Part 3 — Structural assessment

**Strengths.** The problem is real, documented, and inspectable rather than hypothesised. The baseline is genuine, which is rare and valuable. The evaluation design is unusually rigorous for a master's thesis — frozen suite, false-positive measurement, pre-declared reporting rules, negative results pre-registered as reportable. The scope discipline is good: four frameworks not fourteen, four use cases not forty-two, with the reasoning stated. The limitations are candid to a degree that will earn credit. And §8.2.2 — that a security-attentive author still built none of these controls — is a genuine and unplanned finding.

**Weaknesses, in order.**

1. **No evidence exists.** Chapter 7 is empty. Nothing in Chapters 8 or 9 that depends on results can be defended. This is the whole thesis.
2. **Chapter 2 is unpopulated**, so the gap, the novelty positioning, and the contribution claim are all currently arguments rather than findings.
3. **The governance layer is unbuilt.** Chapter 6 documents a baseline and a plan.
4. **The representativeness inference** (Q2) is load-bearing and unevidenced.
5. **Detection and response** is neither designed nor excluded (Q4).

**Verdict on the manuscript as it stands.** A well-designed research programme with a strong problem statement, a rigorous method, and no results. It cannot be submitted. It is, however, in an unusually good position: the hard intellectual work — problem definition, threat characterisation, architecture, and above all the evaluation design — is done, and what remains is execution against a pre-registered plan rather than open-ended design.

**Estimated remaining effort: 25–30 weeks**, per §3.5, of which the literature review (6 weeks) and implementation (6 weeks) dominate.

---

## Part 4 — Ordered recommendations

**Before anything else**

1. **Freeze and tag v0.** If the governance layer is built first and the baseline reconstructed afterwards, the comparison is compromised and this is not recoverable.
2. **Resolve the ethics determination** (§3.8.3). It gates Phase 6 and cannot be deferred.
3. **Verify the test environment.** The only assumption whose failure forces redesign.
4. **Determine whether provenance tagging is protocol-enforced or advisory** (Q3). This is a specification-reading task of perhaps a day, and it determines what §5.7 may claim. Doing it before implementation avoids building toward a claim that cannot be made.

**Then**

5. **Execute the literature review**, searching MCP and agent-mediation security first, since that search determines whether the positioning holds.
6. **Run the MCP health-server survey** (Q2). Cheap, no ethics approval, converts the weakest inference in the thesis into evidence.
7. **Identify the independent adversarial reviewer** (Q7) and secure the commitment now.
8. **Author and freeze the adversarial suite** before implementation. Non-negotiable — it is the difference between an evaluation and a demonstration.

**During writing**

9. **Add detection and response** to Chapter 5 as designed-not-implemented, or exclude it explicitly in §1.9 (Q4).
10. **Move the purpose-declaration limitation** from §8.6 into §5.5, where the design decision is made (Q5).
11. **Arrange clinical classification** of degradation cases (Q10).
12. **Write Appendix H now.** It depends on nothing outstanding and it is what lets an examiner verify the baseline claim.

---

## Part 5 — The single most important thing

Everything in this manuscript is currently a promise. The design is good — better than most theses at this stage — and it is worth exactly nothing until Chapter 7 contains data.

The most dangerous failure mode from here is not that the evaluation produces unfavourable results. It is that implementation consumes the available time and the evaluation is compressed into the final fortnight, producing a thin Chapter 7 that cannot support Chapters 8 and 9. That is how a distinction becomes a pass.

The mitigation is already in the design and must be honoured: **write the adversarial suite in Phase 5 and run it continuously against v0 from that point.** Chapter 7 then accumulates as a by-product of building, rather than being a task that must be started after building ends.
