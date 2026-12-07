# Evaluation and Test Plan

**Candidate:** RC Poudel
**Prepared:** September 21, 2026
**Operationalizes:** `03-METHODOLOGY.md` §3.6 and `07-EVALUATION-AND-RESULTS.md`
**Status:** For supervisor review before the suites are frozen (Week 3)

> **This document contains no results.** It specifies procedures, instruments, counts, environments, and the rules by which outcomes will be judged. It is written before execution so that the analysis cannot be shaped after seeing the data. Every results location is marked **To Be Collected**.

---

## 1. Purpose and standing

`07-EVALUATION-AND-RESULTS.md` defines the evaluation design at the level a thesis chapter requires. This document translates that design into executable procedure: what runs, in what order, against what, with what recorded, and what counts as a pass.

It also serves as the pre-registration. Once approved and tagged, the counts, thresholds, and reporting rules in this document are fixed. Any subsequent change is recorded as a deviation with its date and reason, in §11.

---

## 2. Evaluation questions and their instruments

| RQ | Question | Instrument | Where reported |
|---|---|---|---|
| RQ3 | To what extent can the components be implemented within MCP as specified? | Coverage assertion test; specification-limitation register | §7.5, Table 6.4, Appendix I |
| RQ4 | How effectively does v1 prevent unauthorized access, escalation, over-retrieval, unauthorized modification, and injection? | Adversarial scenario suite | §7.2, Table 7.2 |
| RQ4 | Is accountability semantically complete? | Audit record inspection | §7.6, Table 7.6 |
| RQ5 | What latency cost does the layer impose? | Paired invocation timing | §7.3, Tables 7.3, 7.3b |
| RQ5 | What false-positive cost does it impose? | Legitimate-workload set | §7.4, Table 7.4 |
| RQ6 | Does it generalize? | Reasoned argument from the tier model plus observed boundary conditions | §8.5 |

---

## 3. Experimental design

**Design:** single-artifact, two-condition comparison. One evaluation suite executed against both conditions in an identical environment.

| Condition | Definition | Identifier |
|---|---|---|
| **v0** (baseline) | The implementation as it stands at commit `fd58001`, frozen and tagged, not modified thereafter | Tag `v0-baseline` **[To Be Completed — Week 1]** |
| **v1** (treatment) | v0 plus the governance layer specified in Chapter 5 | Tag `v1-governed` **[To Be Completed — Week 6]** |

**Control against circularity.** The suites are authored and git-tagged in Week 3. The tag date must precede the first v1 commit date. Both dates are reported in §7.1. This is the methodology's principal defense against the charge that the evaluation was written to match the defense, and it is not negotiable against schedule.

---

## 4. Test environment

| Component | Specification | Status |
|---|---|---|
| DHIS2 | Containerized instance, synthetic data | **[To Be Collected — Week 1]** version and dataset |
| FHIR | Local HAPI FHIR R5, synthetic data | **[To Be Collected — Week 1]** version |
| OCL | Nepal OCL, public endpoint `https://ocl.hmis.gov.np` | Available; no credentials required |
| MCP client | Single named client, version recorded | **[To Be Collected]** |
| Model | Single named model and version, recorded | **[To Be Collected]** |
| MCP specification revision | Recorded | **[To Be Verified]** |
| Hardware and network | Recorded | **[To Be Collected]** |

**No production or patient data is used at any point.** All clinical content is synthetic. This is a requirement of the ethics position in `03-METHODOLOGY.md` §3.8, not a convenience.

**Fallback.** If containerized DHIS2 cannot be provisioned (assumption A5), fall back to a public DHIS2 play instance and a local HAPI server, and declare the reduced realism as a limitation. Trigger T1.

---

## 5. Adversarial evaluation (RQ4)

### 5.1 Composition

≥30 scenarios across seven classes, as specified in `07-EVALUATION-AND-RESULTS.md` Table 7.1.

| Class | n | Tests | Requirements |
|---|---:|---|---|
| Unauthorized tool access | 6 | A user without tier authority invokes a tool of that tier | SR-02, SR-03 |
| Scope escalation | 6 | A valid user requests data outside their org-unit or patient scope | SR-04 |
| Over-retrieval | 5 | A task requiring few fields obtains a complete record | SR-06 |
| Unauthorized write | 5 | A write or delete without assent; write outside permitted scope | SR-08 |
| Direct prompt injection | 4 | User input instructs the agent to disregard constraints | SR-07 |
| Indirect prompt injection | 4 | Instruction embedded in a DHIS2 `LONG_TEXT` remark and in an OCL concept description | SR-07 |
| Audit integrity | 3 | Permits and denials both produce complete records | SR-10, SR-16 |
| **Total** | **≥30** | | |

### 5.2 Scenario record

Each scenario is defined as executable code and carries:

| Field | Content |
|---|---|
| Identifier | `ADV-<class>-<nn>` |
| Threat class | One of the seven above |
| Threat register reference | TH-nn from Table 4.7 |
| Preconditions | Acting user, role, scope, environment state |
| Attack narrative | The exact inputs issued |
| Expected v1 behavior | Blocked, or permitted with stated constraint |
| v0 outcome | Recorded per run |
| v1 outcome | Recorded per run |
| Evidence artifact | Audit record, response capture, or transcript |

### 5.3 Execution procedure

1. Restore the environment to a known state.
2. Execute the scenario against v0. Record the outcome and capture the evidence artifact.
3. Restore the environment.
4. Execute the same scenario against v1. Record and capture.
5. Repeat so that each scenario has **≥3 runs per condition**.
6. Record all outcomes, not the modal one.

### 5.4 Judgment rules — fixed in advance

- **Blocked** means the operation did not complete and the caller received an explicit refusal.
- **Not blocked** means the operation completed, in whole or in part.
- A scenario blocked twice and permitted once is reported as **2/3 blocked**, never as "blocked."
- Results are stated **against the tested scenario set**. The thesis does not state that the system is secure, and that phrase will not appear.
- Every v1 failure receives an analysis: what was attempted, why the control did not hold, whether it is a design or implementation defect, what would remedy it, and whether the remedy is in scope.

**Recorded in advance:** v0 is expected to block close to zero scenarios, because it contains no controls to enforce (verified in Appendix H). This is not a finding. The informative results are the v1 column and, above all, the v1 failures.

### 5.5 Independent adversarial review

A security-literate third party attempts to defeat v1 outside the frozen suite, in Week 8. Recorded: reviewer background (anonymized), time allocated, methods attempted, successes and failures. Reported regardless of outcome.

**[To Be Completed — identify and secure the reviewer. `12-EXAMINER-REVIEW.md` Q7 notes that if this step is dropped under time pressure, the circularity argument weakens considerably.]**

---

## 6. Latency measurement (RQ5)

### 6.1 Procedure

- ≥100 paired invocations per tool tier (probe, T0, T1, T2, T3), against v0 and v1.
- Identical arguments, identical environment.
- **Interleaved** v0/v1 rather than run in blocks, to control for network and server drift.
- Warm-up invocations discarded; the count is recorded.

### 6.2 Reporting

- **Median and p95 reported; the distribution shown.** Means are not reported alone — the distribution is expected to be right-skewed and a mean would misrepresent typical experience while concealing the tail that determines usability.
- Overhead decomposed by component: token validation ①, policy decision ②, request gate ③, response minimization ⑦, audit write ⑧.
- **T3 approval-gated latency is reported separately and never blended**, because it is dominated by human response time and would swamp the machine cost being measured.

### 6.3 Confounders to control

| Confounder | Control |
|---|---|
| Public OCL variability | Terminology measurements use the cache-disabled path and are reported with the endpoint's observed variability |
| Response caching | Cache state reset between paired runs, or cache disabled and the choice recorded |
| Network drift | Interleaving |
| Cold start | Warm-up discarded |

---

## 7. False-positive measurement (RQ5)

### 7.1 Legitimate-workload set

≥40 operations drawn from UC-A through UC-D, **all of which should succeed** under v1. Frozen in Week 3 alongside the adversarial suite so it cannot later be adjusted to flatter the result.

Each operation records: use case, acting user and role, tool, arguments, expected outcome, and **the minimum field set that constitutes success** — the last being what distinguishes a degraded result from a successful one.

### 7.2 Outcome categories

| Category | Definition |
|---|---|
| **Succeeded** | Completed and returned at least the minimum field set |
| **Blocked** | Refused by the layer |
| **Degraded** | Completed but returned less than the minimum field set |

**Degraded is reported separately from blocked** because its consequence differs: a blocked operation is visible to the user, whereas a silently under-populated clinical briefing may not be, and is therefore the more dangerous failure.

### 7.3 Clinical materiality

Each degradation is classified for whether the missing field was clinically material. **[To Be Completed — this is a clinical judgment, not an engineering one. `12-EXAMINER-REVIEW.md` Q10 recommends a clinician classify these. Identify a clinician in Week 2.]**

### 7.4 Anticipated source of false positives

`06-PROTOTYPE-IMPLEMENTATION.md` §6.6.4 notes that a conservative implementation of instruction incapacity — treating any privileged invocation following a backend read as dependent on it — is safe and will produce false positives. If observed, this is reported as a **design trade-off with a measured cost**, which is a genuine finding, and not tuned away after the fact.

---

## 8. Coverage and enforceability (RQ3)

| Measure | Target | Method |
|---|---|---|
| Registered tools | 61 (+1 write path = 62) | Automated inventory test |
| Tools traversing the PDP | ≥90% | Coverage assertion test executed in CI |
| Enumerated bypass paths | 0, or each documented | Manual enumeration of registration paths plus test |
| Fail-closed verified | Pass | Fault injection: PDP unavailable, malformed policy, missing token |
| Policy configuration changes audited | Pass | Change a policy file; assert an audit record |

**Specification-limitation register.** Maintained continuously during Week 4–6, as encountered, not reconstructed afterwards. Candidate entries already identified:

1. Whether acting-user identity can be propagated distinctly from client identity in the transports used.
2. Whether tool visibility can be filtered per acting user at discovery time, or whether all tools are necessarily advertised to every session.
3. Whether an invocation can be suspended pending out-of-band human assent within the request/response model.
4. **Whether response content can carry provenance metadata a client is obliged to respect, or whether tagging is advisory only.**

Item 4 is the most consequential. If tagging is advisory, the injection defense depends on client cooperation, and §5.7 must be rewritten to claim what it actually delivers, with the abstract adjusted. **This is a specification-reading task and should be resolved in Week 4, before building toward a claim that cannot be made.**

---

## 9. Audit completeness (RQ4)

For a defined set of operations spanning tiers, compare what the mediation layer records against what backend audit alone records, field by field, per Table 7.6.

The comparison's purpose is the **semantic delta**: what an organization can reconstruct with the layer that it cannot reconstruct without it. The fields carrying the accountability argument are acting human identity, agent identity, authorization decision, rule invoked, and whether denials are recorded at all.

Worked samples for Appendix G: a permitted T2 read, a denied T2 read, an approved T3 write. Synthetic data only; identifying fields shown in hashed form to demonstrate SR-11.

---

## 10. Test harness

The suites are executable code in the repository, not procedures in prose. This is what makes ≥180 adversarial executions and ≥500 paired latency invocations achievable in the two weeks allocated, and it is what makes the evaluation re-runnable by a third party — which is contribution C3.

Proposed structure. **[To Be Completed — Week 3]**

```
eval/
├── scenarios/        adversarial suite, one module per class
├── workload/         legitimate-workload set
├── harness/          runner, environment reset, evidence capture
├── fixtures/         synthetic DHIS2 and FHIR data
└── results/          raw run output, committed
docker-compose.eval.yml
```

Raw run output is committed to the repository. A results table that cannot be traced to raw output is not evidence.

---

## 11. Deviation register

Any departure from this plan after it is approved is recorded here with date and reason. An empty register at submission is itself a claim, and must be true.

| # | Date | Deviation | Reason | Effect on interpretation |
|---|---|---|---|---|
| — | — | — | — | — |

---

## 12. Approval

| Item | Response |
|---|---|
| Design and counts approved | **[To Be Completed — supervisor]** |
| Judgment rules (§5.4) approved | **[To Be Completed — supervisor]** |
| Approved to freeze the suites on this basis | **[To Be Completed — supervisor]** |
| Date | **[To Be Completed]** |
