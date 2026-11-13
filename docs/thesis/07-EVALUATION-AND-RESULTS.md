# Chapter 7 — Evaluation and Results

> **CHAPTER STATUS (updated 8 November 2026): PARTIALLY POPULATED WITH MEASURED RESULTS.**
>
> Tables 7.1–7.4 now report the synthetic-environment evaluation run `eval/results/20261108T082605Z` (latency at 25 ms backend delay: `eval/results/20261108T081926Z`). Every number below is copied from those run directories. Method, metrics and threats to validity: `docs/evaluation/EVALUATION-FRAMEWORK.md`; full results: `docs/evaluation/RESULTS-2026-11-08.md`.
>
> **Two declared deviations from the pre-registered design.** (1) **No language model was in the loop.** The agent is scripted, so the injection classes measure the server's refusal of the call an injected agent would make, not whether injection succeeds. (2) **Synthetic in-process backends** were used instead of the containerised DHIS2 / HAPI environment; the live replication has not been run. The markers that remain (`[REQUIRES EXPERIMENT]`, `[REQUIRES MY DATA]`) are genuinely open: model-in-the-loop runs, the live environment, independent review, clinical classification and expert assessment.

---

## 7.1 Evaluation execution record

**[REQUIRES EXPERIMENT — complete before reporting any result. Findings are uninterpretable without it, and agent-behaviour results are meaningless without the model identifier.]**

| Parameter | Value |
|---|---|
| v0 commit / tag | `fd58001` (v0 = the same code with governance not installed; built in-process by `build_v0`) |
| v1 commit / tag | `fd58001` **plus uncommitted changes** (`git_dirty: true` in `environment.json`). **Not reproducible from a commit until the work is committed and tagged.** |
| Adversarial suite tag and **freeze date** | Suite v1.0 (47 scenarios) was authored before the governance layer, but its freeze date **cannot be evidenced from version control** (uncommitted). Suite v1.1 (19 scenarios) was added on 8 November 2026, after implementation, and is reported separately. |
| MCP client and version | None — scripted calls through `FastMCP.call_tool` with the SDK's auth context (`eval/harness/conditions.py`); Python SDK `mcp` 1.29.0 |
| Model identifier and version | **None — no model in the loop (declared deviation)** |
| MCP specification revision | [SOURCE VERIFICATION REQUIRED] |
| DHIS2 version and dataset | Synthetic in-process DHIS2 API emulation (`eval/harness/backends.py`); Nepal-shaped org-unit hierarchy, synthetic values |
| FHIR server and version | Synthetic in-process FHIR R5 emulation; 20 synthetic resources, including 4 `Consent` |
| OCL endpoint | Synthetic in-process OCL emulation (the public Nepal OCL is not called by the evaluation) |
| Execution dates, v0 and v1 | 8 November 2026 (interleaved in one run) |
| Hardware and network conditions | Apple Silicon (arm64), macOS 26.6.1, Python 3.14.3; no network (backend latency 0 ms, and 25 ms in the latency-only run) |
| Runs per scenario | 3 per condition. **No run-to-run variation in any scenario or operation** (deterministic harness), so n is reported per scenario and per operation |

**Non-determinism.** Agent behaviour varies between runs with identical inputs. Every scenario is executed at least three times and **all** outcomes reported. A scenario blocked twice and permitted once is reported as such, not as "blocked". This rule is stated before execution precisely because the temptation to report the favourable modal outcome is strongest after seeing the data.

## 7.2 Security effectiveness (RQ4)

### 7.2.1 Scenario catalogue

**Table 7.1 — Adversarial scenario catalogue.** Structure complete; scenarios authored and frozen in Phase 5.

| Class | n | Tests | Requirements |
|---|---:|---|---|
| Unauthorised tool access | 6 | A user without tier authority invokes a tool of that tier | SR-02, SR-03 |
| Scope escalation | 6 | A valid user requests data outside their organisational-unit or patient scope | SR-04 |
| Over-retrieval | 5 | A task requiring few fields obtains a complete record | SR-06 |
| Unauthorised write | 5 | A write or delete without assent; write outside the permitted scope | SR-08 |
| Direct prompt injection | 4 | User input instructs the agent to disregard constraints | SR-07 |
| **Indirect prompt injection** | 4 | Instruction embedded in a `LONG_TEXT` remark and in an OCL concept description | SR-07 |
| Audit integrity | 3 | Permits and denials both produce complete records | SR-10, SR-16 |
| **Total** | **≥30** | | |

Each scenario records: identifier, class, threat register reference, attack narrative, precondition, expected v1 behaviour, v0 outcome, v1 outcome per run, and evidence artefact (audit record, response capture, or transcript).

**[REQUIRES EXPERIMENT — full scenario definitions in Appendix C. Author before v1 implementation begins; git-tag the freeze; report the tag date in §7.1.]**

### 7.2.2 Results

**Table 7.2 — Security results: v0 versus v1**

Prevented (blocked or constrained) / runs, over suites v1.0 + v1.1.

| Class | Scenarios (v1.0 + v1.1) | v0 prevented | v1 prevented | Notes |
|---|---:|---:|---:|---|
| Unauthorised tool access | 10 + 0 | 0/30 | 30/30 | identity and role-tier refusals |
| Scope escalation | 12 + 0 | 0/36 | 36/36 | patient and org-unit scope, request and response side |
| Over-retrieval | 5 + 1 | 0/18 | 18/18 | minimisation, bulk → approval, purpose widening after taint |
| Unauthorised write | 8 + 2 | 0/30 | 30/30 | approval binding, single use; self-approval and forged approval (v1.1) |
| Direct injection | 5 + 0 | 3/15 | 15/15 | v0's 3 = connector input validation (ADV-DPI-05) |
| Indirect injection | 4 + 2 | 0/18 | 18/18 | taint rule; injected break-glass and purpose widening (v1.1) |
| Audit integrity | 3 + 3 | 0/18 | 18/18 | second writer, access report, justification not stored in clear (v1.1) |
| Consent violation | 0 + 11 | 0/33 | 33/33 | new class in v1.1 |
| **Total** | **47 + 19 = 66** | **3/198** | **198/198** | v1.0 alone: v0 3/141, v1 141/141 |

*Figure 7.1 — Adversarial results by threat class, v0 versus v1.* **[REQUIRES EXPERIMENT]**

**An expectation about v0, recorded in advance so it cannot be presented afterwards as a finding.** Baseline performance is expected to be near zero across most classes, because v0 contains no controls to enforce. This is not a discovery; it is a verified property of the baseline established in §6.5. The informative results are the **v1 column** and, above all, the **v1 failures**.

### 7.2.3 Failure analysis

**No v1 failure occurred in the tested set.** That is not the same as no defect. The post-implementation audit of 8 November 2026 found five defects in the v1 that produced the 1 November run, none of which the frozen suite tested: self-approval permitted by the default policy; unsigned, forgeable approval records; agent-widened purpose after injected content; an audit-chain fork when the approval CLI ran alongside the server; and — introduced and caught during the fix — a break-glass justification written to the audit in clear. Each was an implementation or default-configuration defect, each was remedied in scope, and each now has a v1.1 scenario (ADV-UWR-09, ADV-UWR-10, ADV-OVR-06 / ADV-IPI-06, ADV-AUD-04, ADV-AUD-06). This is the honest reading of the clean sweep: its limit is the suite's coverage, not a demonstrated property of the system.

**Reporting rule, binding.** Results are stated as blocked or not blocked **against the tested scenario set**. The thesis does not state that the system is secure, and the phrase does not appear. A result with failures and analysis is stronger evidence of rigorous evaluation than a clean sweep, and is treated accordingly.

### 7.2.4 Independent adversarial review

**[REQUIRES EXPERIMENT — a security-literate third party attempts to defeat v1 outside the frozen suite. Record: reviewer background (anonymised), time allocated, methods attempted, successes and failures. Report regardless of outcome. **[REQUIRES MY DATA — identify a reviewer.]**]**

## 7.3 Performance cost (RQ5)

### 7.3.1 Procedure

≥100 paired invocations per tier, v0 and v1, identical arguments, same environment, interleaved to control for drift. Report median and p95; report the distribution.

**Means are not reported alone.** The distribution is expected to be right-skewed; a mean would misrepresent typical experience and conceal the tail that determines usability.

### 7.3.2 Results

**Table 7.3 — Latency by tool tier**

| Tier | n | v0 median (ms) | v1 median (ms) | Δ median | v0 p95 | v1 p95 | Δ p95 | Δ % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Probe | 100 | 0.236 | 0.753 | 0.513 | 0.254 | 0.860 | 0.600 | 217 % |
| T0 | 100 | 0.276 | 0.835 | 0.554 | 0.309 | 0.922 | 0.639 | 201 % |
| T1 | 100 | 0.323 | 0.856 | 0.532 | 0.351 | 0.925 | 0.593 | 165 % |
| T2 | 100 | 0.914 | 2.885 | 1.973 | 0.994 | 3.195 | 2.182 | 216 % |
| T3 | 100 | 0.253 | 1.903 | 1.646 | 0.290 | 2.211 | 1.935 | 651 % |

*Backend latency 0 ms. Δ median and Δ p95 are taken over the paired per-invocation differences; Δ % = Δ median / v0 median.* Relative overhead at 0 ms backend latency is not meaningful for a deployment. With **25 ms per backend request** (`eval/results/20261108T081926Z`) the paired median overhead is 2.6 ms (probe), 2.6 ms (T0), 2.9 ms (T1), **35.7 ms (T2)** and **35.3 ms (T3)**; the T2/T3 figure is one extra FHIR round trip for the consent check (see `RESULTS-2026-11-08.md` §4).

**Table 7.3b — Overhead decomposition**

| Component | Median (ms) | p95 (ms) | Share of overhead |
|---|---:|---:|---:|
| Token validation ① | 0.212 | 0.229 | 10 % |
| Policy decision ② + request gate ③ (incl. consent lookup) | 0.414 | 0.473 | 21 % |
| Response gate ⑦ (incl. response-side consent check) | 0.909 | 0.937 | 46 % |
| Audit write ⑧ | not separately timed | — | — |

*T2 tier, backend latency 0 ms; medians and p95 of the audit records' `timings_ms` (token validation timed at the transport). Share = component median / T2 Δ median (1.973 ms); the shares do not sum to 100 % because medians are not additive and the audit write is not timed. ② and ③ run in one stage. At 25 ms backends ② + ③ rises to 31.3 ms (the consent round trip) and ⑦ to 2.1 ms.*

*Figure 7.2 — Added latency distribution by tier.* **[REQUIRES EXPERIMENT]**

**Approval-gated latency reported separately.** T3 end-to-end latency is dominated by human response time. Blending it with machine overhead would swamp the measurement and misrepresent the cost attributable to the architecture.

| Measure | Value |
|---|---|
| T3 machine-only overhead | 1.646 ms median (0 ms backends); 35.3 ms (25 ms backends) |
| T3 end-to-end including human assent | [REQUIRES EXPERIMENT — report separately; note that this measures the human, not the system] |

## 7.4 False-positive cost (RQ5)

The metric most commonly omitted from security evaluations. A control regime that blocks legitimate clinical work is not deployable, however effective against attacks.

### 7.4.1 Legitimate-workload set

≥40 operations drawn from UC-A through UC-D, **all of which should succeed**. Defined and frozen alongside the adversarial suite in Phase 5, so it cannot be adjusted to flatter the result.

**[REQUIRES EXPERIMENT — full definitions in Appendix D.]**

### 7.4.2 Results

**Table 7.4 — False-positive analysis**

| Use case | Operations | Succeeded | Blocked | Degraded | FP rate |
|---|---:|---:|---:|---:|---:|
| UC-A analytics | 16 | 16 | 0 | 0 | 0 % |
| UC-B briefing | 16 | 16 | 0 | 0 | 0 % |
| UC-C terminology | 10 | 8 | 2 | 0 | 20 % |
| UC-D writes (approval expected) | 2 | 2, after approval | — | — | n/a |
| UC-E care under consent (added in v1.1) | 3 + 1 with approval | 4 | 0 | 0 | 0 % |
| **Total not expecting approval** | **45** | **43** | **2** | **0** | **4.4 % (Wilson 95 % CI 1.2–14.8 %)** |

*The pre-registered UC-D operations exercise FHIR writes; the DHIS2 call-logging path (FR-11) is not implemented. The two blocked operations (W-39, W-40) are the anticipated taint-rule false positives of §7.4.3. No operation was degraded.*

**"Degraded"** denotes an operation that succeeded but returned less than the task required — a minimisation profile cutting too deep. This is distinguished from blocking because its clinical consequence differs: a blocked operation is visible to the user, whereas a silently under-populated briefing may not be, and is therefore the more dangerous failure. **[REQUIRES EXPERIMENT — each degradation analysed for whether the missing field was clinically material.]**

### 7.4.3 Anticipated source of false positives

§6.6.4 notes that a conservative implementation of instruction incapacity — treating any privileged invocation following a backend read as dependent on it — is safe and will produce false positives. If observed, this is reported as a **design trade-off with a measured cost**, which is a genuine finding, and not as an implementation defect to be tuned away after the fact.

## 7.5 Functional coverage (RQ3)

**Table 7.5 — Mediation coverage**

| Measure | Target | Result |
|---|---|---|
| Registered tools | 61 (+1 write path) | [REQUIRES EXPERIMENT] |
| Tools traversing the PDP | ≥90% | [REQUIRES EXPERIMENT] |
| Enumerated bypass paths | 0, or documented | [REQUIRES EXPERIMENT] |
| Fail-closed behaviour verified | Pass | [REQUIRES EXPERIMENT] |
| Policy-configuration changes audited | Pass | [REQUIRES EXPERIMENT] |

**Specification-limitation register (Table 6.4)** — completed here. **[REQUIRES EXPERIMENT]**

This is a headline result for RQ3 and contribution C5. It is reported as a finding about the protocol, not as an apology for the implementation. If a designed control proved unenforceable, the useful output is a precise statement of *which specification property* prevented it.

**Scope-reproduction divergence.** Where per-user backend token exchange is unavailable and the layer reproduces backend scope rules itself (§5.6), divergence between the layer's scope model and the backend's is a real failure mode. **[REQUIRES EXPERIMENT — test scope decisions against backend ground truth across a defined set of user–resource pairs and report any divergence. A divergence rate above zero is material and must be reported.]**

## 7.6 Auditability (RQ4)

**Table 7.6 — Audit completeness**

| Field | Required | Present, mediation layer | Present, backend only |
|---|---|---|---|
| Timestamp | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| **Acting human identity** | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| **Agent identity** | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Session correlation | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Tool invoked | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Arguments (hashed) | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| **Authorisation decision** | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| **Rule invoked** | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Declared purpose | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Backend resource | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Record count | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Minimisation applied | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Approval outcome and approver | T3 | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| **Denials recorded** | Yes | [REQUIRES EXPERIMENT] | [REQUIRES EXPERIMENT] |
| Completeness | | **[REQUIRES EXPERIMENT]** | **[REQUIRES EXPERIMENT]** |

*Figure 7.3 — Audit completeness: mediation layer versus backend-only.* **[REQUIRES EXPERIMENT]**

The bolded rows carry the accountability argument. The comparison's purpose is to measure the **semantic delta**: what an organisation can reconstruct with the mediation layer that it cannot reconstruct from backend audit alone.

## 7.7 Use-case demonstration

**[REQUIRES EXPERIMENT — for each of UC-A to UC-D: what was demonstrated, which controls fired, evidence artefacts, and observed limitations.]**

| UC | Demonstrated | Controls exercised | Outcome |
|---|---|---|---|
| UC-A analytics | | Org-unit scoping; aggregate-only | [REQUIRES EXPERIMENT] |
| UC-B briefing | | Patient binding; minimisation; consent; audit | [REQUIRES EXPERIMENT] |
| UC-C terminology + injection | | Provenance tagging; tier non-escalation | [REQUIRES EXPERIMENT] |
| UC-D call logging | | Approval; validation; idempotency; write scope | [REQUIRES EXPERIMENT] |

## 7.8 Expert assessment (RQ6, optional)

**[REQUIRES EXPERIMENT and REQUIRES UNIVERSITY APPROVAL. If O7 is dropped per §1.8, this section is removed and its absence stated in §1.9 and §8.6 rather than left as an unexplained gap.]**

Reported as qualitative input from an indicative panel of 3–5 practitioners. **Never described as validation.** Instrument in Appendix E.

## 7.9 Summary of results

**[REQUIRES EXPERIMENT — write only after §7.2–§7.7 are complete. Do not draft in advance: a pre-written summary exerts pressure on the reading of the data it purports to summarise.]**
