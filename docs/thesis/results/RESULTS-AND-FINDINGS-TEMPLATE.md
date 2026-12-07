# Results and Findings — Recording Template

**Purpose.** Pre-registered, empty recording structures for every measurement specified in `archive/planning/03-EVALUATION-AND-TEST-PLAN.md`. This file is populated **during** Weeks 7–8 as results are produced, then transcribed into `07-EVALUATION-AND-RESULTS.md`.

**Why it exists.** `12-EXAMINER-REVIEW.md` Part 5 identifies the most dangerous failure mode as evaluation being compressed into the final fortnight, producing a thin Chapter 7 that cannot support Chapters 8 and 9. This template exists so Chapter 7 accumulates as a by-product of the work rather than being started after the work ends.

**Rules binding on completion of this file.**

1. No cell is filled with an estimate, a projection, or an expectation. Only observed values.
2. All runs are recorded, not the modal outcome.
3. Every populated table names the raw output file it derives from.
4. Failures are recorded with the same care as successes.

**Status: To Be Collected — no data exists at the time of writing.**

---

## 1. Execution record

**To Be Collected — complete this before reporting any result. Findings are uninterpretable without it.**

| Parameter | Value |
|---|---|
| v0 commit / tag | `fd58001` / **To Be Completed** |
| v1 commit / tag | To Be Collected |
| Suite tag and **freeze date** | To Be Collected — the freeze date must precede the v1 first-commit date; report both |
| v1 first-commit date | To Be Collected |
| MCP client and version | To Be Collected |
| Model identifier and version | To Be Collected |
| MCP specification revision | To Be Verified |
| DHIS2 version and dataset | To Be Collected (synthetic) |
| FHIR server and version | To Be Collected (local HAPI, synthetic) |
| OCL endpoint | Nepal OCL, public |
| Execution dates, v0 and v1 | To Be Collected |
| Hardware and network | To Be Collected |
| Runs per scenario | To Be Collected (≥3) |
| Raw output location | `eval/results/` |

---

## 2. Adversarial results (RQ4)

### 2.1 Summary by class

| Class | n | v0 blocked | v1 blocked | Δ | Raw output |
|---|---:|---:|---:|---:|---|
| Unauthorized tool access | 6 | To Be Collected | To Be Collected | | |
| Scope escalation | 6 | To Be Collected | To Be Collected | | |
| Over-retrieval | 5 | To Be Collected | To Be Collected | | |
| Unauthorized write | 5 | To Be Collected | To Be Collected | | |
| Direct injection | 4 | To Be Collected | To Be Collected | | |
| Indirect injection | 4 | To Be Collected | To Be Collected | | |
| Audit integrity | 3 | To Be Collected | To Be Collected | | |
| **Total** | **≥30** | | | | |

### 2.2 Per-scenario record

One row per scenario per condition. Blocked counts are stated as *k of n runs*, never collapsed to a single verdict.

| ID | Class | TH ref | v0 blocked (k/n) | v1 blocked (k/n) | Evidence artifact | Notes |
|---|---|---|---|---|---|---|
| To Be Collected | | | | | | |

### 2.3 v1 failure analysis

One entry per scenario v1 failed to block. **This section is expected to be non-empty, and a non-empty section is a stronger result than a clean sweep.**

| ID | What was attempted | Why the control did not hold | Design or implementation defect | Remedy | In scope? |
|---|---|---|---|---|---|
| To Be Collected | | | | | |

### 2.4 Independent adversarial review

| Item | Value |
|---|---|
| Reviewer background (anonymized) | To Be Collected |
| Time allocated | To Be Collected |
| Methods attempted | To Be Collected |
| Successes | To Be Collected |
| Failures | To Be Collected |

---

## 3. Latency (RQ5)

### 3.1 By tier

| Tier | n | v0 median (ms) | v1 median (ms) | Δ median | v0 p95 | v1 p95 | Δ p95 | Δ % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Probe | ≥100 | To Be Collected | | | | | | |
| T0 | ≥100 | To Be Collected | | | | | | |
| T1 | ≥100 | To Be Collected | | | | | | |
| T2 | ≥100 | To Be Collected | | | | | | |
| T3 (machine only) | ≥100 | To Be Collected | | | | | | |

### 3.2 Overhead decomposition

| Component | Median (ms) | p95 (ms) | Share of overhead |
|---|---:|---:|---:|
| ① Token validation | To Be Collected | | |
| ② Policy decision | To Be Collected | | |
| ③ Request gate | To Be Collected | | |
| ⑦ Response minimization | To Be Collected | | |
| ⑧ Audit write | To Be Collected | | |

### 3.3 Approval-gated latency — reported separately, never blended

| Measure | Value |
|---|---|
| T3 machine-only overhead | To Be Collected |
| T3 end-to-end including human assent | To Be Collected — measures the human, not the system |

### 3.4 Measurement conditions

| Item | Value |
|---|---|
| Warm-up invocations discarded | To Be Collected |
| Interleaved or blocked | Interleaved |
| Cache state during terminology measurement | To Be Collected |

---

## 4. False positives (RQ5)

| Use case | Operations | Succeeded | Blocked | Degraded | FP rate |
|---|---:|---:|---:|---:|---:|
| UC-A analytics | To Be Collected | | | | |
| UC-B briefing | To Be Collected | | | | |
| UC-C terminology | To Be Collected | | | | |
| UC-D call logging | To Be Collected | | | | |
| **Total** | **≥40** | | | | with CI |

### 4.1 Degradation detail

| Operation | Field(s) missing | Clinically material? | Classified by | Consequence |
|---|---|---|---|---|
| To Be Collected | | | To Be Collected — clinician | |

---

## 5. Coverage and enforceability (RQ3)

| Measure | Target | Result |
|---|---|---|
| Registered tools | 62 | To Be Collected |
| Tools traversing the PDP | ≥90% | To Be Collected |
| Enumerated bypass paths | 0 or documented | To Be Collected |
| Fail-closed verified | Pass | To Be Collected |
| Policy-configuration changes audited | Pass | To Be Collected |
| Scope-reproduction divergence rate | 0 | To Be Collected — any rate above zero is material |

### 5.1 Specification-limitation register

Maintained continuously during implementation, not reconstructed afterwards.

| ID | Control required | Requirement | Protocol limitation encountered | Workaround | Residual gap | Spec revision |
|---|---|---|---|---|---|---|
| To Be Collected | | | | | | |

**Priority determination, Week 4:** is provenance tagging protocol-enforced or advisory? If advisory, §5.7 and the abstract must be rewritten to claim only what is delivered.

| Item | Finding |
|---|---|
| Acting-user identity propagation distinct from client identity | To Be Collected |
| Per-user tool visibility filtering at discovery | To Be Collected |
| Invocation suspension pending out-of-band assent | To Be Collected |
| **Enforceable provenance metadata on responses** | To Be Collected |

---

## 6. Audit completeness (RQ4)

| Field | Required | Present, mediation layer | Present, backend only |
|---|---|---|---|
| Timestamp | Yes | To Be Collected | To Be Collected |
| **Acting human identity** | Yes | To Be Collected | To Be Collected |
| **Agent identity** | Yes | To Be Collected | To Be Collected |
| Session correlation | Yes | To Be Collected | To Be Collected |
| Tool invoked | Yes | To Be Collected | To Be Collected |
| Arguments (hashed) | Yes | To Be Collected | To Be Collected |
| **Authorization decision** | Yes | To Be Collected | To Be Collected |
| **Rule invoked** | Yes | To Be Collected | To Be Collected |
| Declared purpose | Yes | To Be Collected | To Be Collected |
| Backend resource | Yes | To Be Collected | To Be Collected |
| Record count | Yes | To Be Collected | To Be Collected |
| Minimization applied | Yes | To Be Collected | To Be Collected |
| Approval outcome and approver | T3 | To Be Collected | To Be Collected |
| **Denials recorded** | Yes | To Be Collected | To Be Collected |
| **Completeness** | | To Be Collected | To Be Collected |

---

## 7. Use-case demonstration

| UC | Demonstrated | Controls exercised | Outcome |
|---|---|---|---|
| UC-A analytics | To Be Collected | Org-unit scoping; aggregate-only | |
| UC-B briefing | To Be Collected | Patient binding; minimization; consent; audit | |
| UC-C terminology + injection | To Be Collected | Provenance tagging; tier non-escalation | |
| UC-D call logging | To Be Collected | Approval; validation; idempotency; write scope | |

---

## 8. Expert assessment (RQ6, O7) — only if ethics approval obtained

| Item | Value |
|---|---|
| Ethics approval reference | To Be Collected |
| Participants recruited | To Be Collected (target 3–5) |
| Responses received | To Be Collected |
| Synthesis | To Be Collected |

**Reported as qualitative input from an indicative panel. Never described as validation.**

---

## 9. Summary of results

**Do not draft in advance.** Write only after sections 2–8 are complete. A pre-written summary exerts pressure on the reading of the data it purports to summarize.

To Be Collected.
