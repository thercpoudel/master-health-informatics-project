# Thesis Readiness Report

**Thesis:** Design and Evaluation of an MCP-Based Governance Framework for Secure AI-Agent Access to Interoperable Digital Health Systems in Nepal
**Date:** 8 November 2026 · **Code state:** commit `fd58001` + uncommitted work (nothing below is reproducible from a commit until it is committed and tagged)
**Evidence base:** `pytest` (205 passed), `ruff check .` (clean), `digital-health-mcp-governance inventory` (63/63 tools tiered), evaluation runs `eval/results/20261108T082605Z` and `eval/results/20261108T081926Z`.

Status legend: **Verified** — implemented and demonstrated by a named test or evaluation scenario. **Partial** — implemented with a stated gap. **Not implemented**. **Not verifiable here** — depends on deployment, or on resources this environment did not have.

---

## 1. Verdict

| | Score (0–100) | Change since the 8 Nov audit |
|---|---:|---|
| Research prototype (artifact) | **82** | +10: consent enforcement, separation of duties, signed approvals, multi-writer audit, PR-04 access report, TLS gate, 19 new scenarios |
| Thesis manuscript | **55** | +10: Ch. 6 register and status, Ch. 7 results populated; Ch. 2, Ch. 6 §6.5–6.6 and Ch. 8–9 not yet revised |

**Verdict: CONDITIONALLY READY for the implementation and evaluation; NOT READY for submission as a manuscript.** The artifact now demonstrates every capability the title promises — patient-level authorisation, consent, task-specific minimisation, least privilege, read/write control and auditability — on synthetic infrastructure, with measured security, false-positive and latency results. Submission still requires: the work committed and tagged; the literature review executed; Chapters 6, 8 and 9 revised against the code and results; and the two evaluation deviations (no model in the loop; synthetic backends) declared or remedied.

---

## 2. Requirement-by-requirement status

### Functional

| ID | Requirement | Status | Evidence / gap |
|---|---|---|---|
| FR-01 | Mediate every tool without modifying tools | **Verified** | `layer.py::attach`; COR-12; inventory 63/63; `test_interception_holds_over_the_mcp_protocol`. Relies on a private SDK method (SL-01) |
| FR-02 | Authenticated acting human per invocation | **Verified** | ADV-UTA-01..10; `tests/test_governance_http.py`. stdio = one fixed user (SL-02) |
| FR-03 | Per-invocation, per-user, per-tool decision | **Verified** | `policy.py`; ADV-UTA-02..04 |
| FR-04 | Bind to org-unit and patient scope | **Verified** (FHIR, DHIS2 aggregate) / **Partial** (DHIS2 tracker) | ADV-SCO-01..12, COR-07, COR-08. Tracker events are org-unit scoped only |
| FR-05 | Reduce responses to task-required fields | **Partial** | Purpose redaction (ADV-OVR-01, 02, 05). Top-level fields only; FHIR only; purpose agent-declared |
| FR-06 | Suspend T3 pending human assent | **Verified** | ADV-UWR-01, 05, 06, 09, 10; separation of duties enforced |
| FR-07 | Audit every invocation incl. denials | **Verified** | COR-10, ADV-AUD-01 |
| FR-08 | Mark backend content as non-instructional | **Partial** | Envelope is advisory (SL-04); the taint rule is enforced: ADV-IPI-01..06 |
| FR-09 | Consent preconditions | **Verified** (FHIR `Consent`) / **Not implemented** (DHIS2 consent artefacts) | ADV-CNS-01..11, COR-14, `tests/test_governance_consent.py` |
| FR-10 | Global read-only mode | **Verified** | ADV-UWR-08 |
| FR-11 | Narrow validated DHIS2 write path (UC-D) | **Not implemented** | No DHIS2 write tool exists |
| FR-12 | Refuse plain HTTP backends | **Verified** (startup check) | `test_insecure_backends_are_refused_unless_sandboxed` |

### Security

| ID | Status | Evidence / gap |
|---|---|---|
| SR-01 Verified token identity | **Verified** | ADV-UTA-05..10 (expired, forged, alg=none, HS256, audience, rogue key) |
| SR-02 PDP separate from PEP | **Verified** | `policy.py` vs `layer.py` |
| SR-03 No bypass of the enforcement point | **Verified** (for the pinned SDK) | COR-12; SL-01 |
| SR-04 Minimum backend credentials | **Not verifiable here** | A deployment property the layer cannot enforce (SL-08) |
| SR-05 Argument validation | **Partial** | Pydantic types and path-segment validation (ADV-DPI-05); no FHIR profile validation of write bodies |
| SR-06 Response reduction | **Partial** | As FR-05 |
| SR-07 Content cannot initiate privileged calls | **Partial** | Taint rule verified, including purpose widening and break-glass after taint; coarse (2 false positives) |
| SR-08 Human assent for consequential operations | **Verified** | ADV-UWR-*, ADV-CNS-07 |
| SR-09 Bounded volume; thresholds → approval | **Partial** | Per-call caps, bulk → approval (ADV-OVR-03, 04); no cumulative budget |
| SR-10 Append-only audit of all invocations | **Verified** (tamper-evident) | ADV-AUD-01, 02, 04; not tamper-proof (no external anchoring) |
| SR-11 No unnecessary identifiers in audit | **Verified** | ADV-AUD-03, ADV-AUD-06; HMAC key mandatory |
| SR-12 Encrypted backend transport | **Verified** (startup check) | As FR-12 |
| SR-13 Separation of duties | **Verified** (approvals) | ADV-UWR-09; `test_separation_of_duties`. Broader admin/clinical duty separation is not modelled |
| SR-14 Fail closed | **Verified** | COR-13; `consent-unverifiable` tests |

### Privacy and governance

| ID | Status | Evidence / gap |
|---|---|---|
| PR-01 Purpose limitation | **Partial** | Purpose drives minimisation and the consent purpose-of-use; it is agent-declared (SL-07) |
| PR-02 Minimum necessary | **Partial** | As FR-05 |
| PR-03 Consent honoured; override only with recorded justification | **Verified** (FHIR) | Break-glass → human approval; justification hashed in the audit (ADV-CNS-07, ADV-IPI-05, ADV-AUD-06, W-48) |
| PR-04 Data subject's access records reconstructible | **Verified** | `access-report --patient`; ADV-AUD-05 |
| PR-05 Distinguish AI output from clinical judgement | **Not implemented** | Outside a server's control (client presentation) |
| GR-01 Policy as reviewable configuration | **Verified** | `default_policy.json` v1.1.0 |
| GR-02 Policy changes audited | **Partial** | Policy SHA-256 on every record + `policy_loaded`; no approval workflow for policy edits |
| GR-03 No-write mode | **Verified** | As FR-10 |
| GR-04 Unenforceable controls documented | **Verified** | Ch. 6 §6.7, SL-01..08 (mapping to spec revisions pending) |

---

## 3. What changed in this revision (8 November 2026)

| Area | Change | Files |
|---|---|---|
| Consent | FHIR R5/R4 `Consent` evaluator; PDP pre-check, search exclusion, response-side withholding; break-glass via approval | `governance/consent.py`, `policy.py`, `response.py`, `layer.py`, `tools.py`, `default_policy.json` |
| Approvals | `authorise_decision` (verified approver, approver role, no self-approval); HMAC-signed records; default policy hardened | `approvals.py`, `cli.py`, `default_policy.json` |
| Injection | Purpose widening and break-glass after taint → approval | `layer.py` |
| Audit | Multi-writer-safe chain (flock + real tail); per-patient hashed `patients` field; `access-report`; approval reasons scrubbed | `audit.py`, `layer.py`, `cli.py` |
| Configuration | Mandatory audit key; approval key; backend TLS gate | `config.py`, `.env.example` |
| Platform | `mcp>=1.29.0` pin; CI lint fixed (docs scripts) | `pyproject.toml`, `docs/**/*.py` |
| Tests | 168 → 205: `test_governance_consent.py`, `test_governance_hardening.py`, new harness cases; shared fixtures moved to `conftest.py`; existing tests updated where the secure defaults changed expected behaviour (reason stated in each) | `tests/` |
| Evaluation | Suite v1.1 (19 scenarios, incl. class *Consent violation*), 4 consent workload operations, COR-14, suite-separated reporting, production approval rule used by the harness | `eval/` |
| Docs | Architecture and security model; evaluation framework; results; Ch. 6 register; Ch. 7 results | `docs/architecture/`, `docs/evaluation/`, `docs/thesis/06-*`, `07-*` |

**Defects found and fixed:** self-approval permitted by default; forgeable approval files; agent-widened purpose after injection; audit-chain fork with the approval CLI (reproduced); unkeyed identifier hashing allowed; break-glass justification written to the audit in clear (caught by its own test); records outside a user's scope counted as consent withholdings (ordering, caught by test); a stale HTTP test assertion; CI lint failing on docs scripts.

---

## 4. Requires supervisor review

1. **Declared deviations.** No language model in the loop; synthetic backends instead of the containerised environment. Decide: declare and keep, or add a model-in-the-loop arm (5–10 injection scenarios × ≥3 runs) before submission.
2. **Post-hoc suite v1.1.** Written after implementation by the implementer and reported separately. Confirm this is acceptable, and whether an independent reviewer can add blind scenarios.
3. **Consent design choices.** Default `opt-out` (only an explicit refusal denies) versus `opt-in`; break-glass requiring *prior* human approval (safer, but it delays emergency care — clinically significant); actor-restricted provisions never granting.
4. **Purpose remains agent-declared** on an untainted session (usability versus least privilege).
5. **Consent latency cost** (one FHIR round trip per gated call, ~2× T2 latency at 25 ms backends), and whether a cache or token-carried consent is acceptable in the Discussion.
6. **The "Nepal" commitment in the title.** The Nepal-specific evidence is the Bikram Sambat refusal, Nepal OCL validation, Nepal-shaped org units and the survey; Amakomaya's own FHIR IG profiles and DHIS2 TeleCallConsent are not exercised.

## 5. Requires ethics approval (or confirmation it is not needed)

- **The questionnaire** (`docs/raw_data/…(Responses).xlsx`) holds real participant responses; confirm the approval covers its storage and use. It is now git-ignored. `SYNTHETIC-pilot-responses.xlsx` is machine-generated and must never be reported as data.
- **Any model-in-the-loop experiment**, if added: synthetic data only, as now.
- **Any use of real Amakomaya or HMIS data.** None is used anywhere in this repository; using it would need ethics approval and a data-sharing agreement.

## 6. Requires real-world validation

- A live **Keycloak + HAPI FHIR** run (`docker-compose.eval.yml`; procedure in `docs/evaluation/EVALUATION-FRAMEWORK.md` §5.1), in particular HAPI's support for `Consent?patient=a,b&status=active`. Docker was not available in this environment, so this was **not run**.
- A real **DHIS2** instance (not containerised here).
- **Clinician assessment** of the minimisation profiles, consent behaviour and break-glass flow.
- **Legal basis**: the Nepal Individual Privacy Act 2075 and related instruments are still marked `[verify]` in Ch. 4.
- The **MCP specification revision** for each limitation-register entry.

## 7. Not implemented (state as limitations or future work)

FR-11 DHIS2 write path; DHIS2 tracker-level patient scope, consent and minimisation; nested-field minimisation; cumulative volume budgets and small-cell suppression; per-user tool discovery; token exchange / end-to-end user identity to backends; external audit anchoring; multi-process or horizontally scaled state; PR-05.

---

## 8. Immediate next steps (in order)

1. **Commit and tag** (`v0` = `fd58001`; `v1` = this work), then re-run `python -m eval run` from the clean tag so `git_dirty` is false. *Not done here: committing was not requested.*
2. Execute the literature search and restate the Ch. 2 gap.
3. Revise Ch. 6 §6.5–6.6 against the code, and Ch. 8–9 against `docs/evaluation/RESULTS-2026-11-08.md`.
4. Declare the deviations (or run the model-in-the-loop arm); run live mode where Docker is available.
5. Add TH-21 (consent violation) to the Ch. 4 threat register, and the FR-09 / PR-03 evidence to the traceability tables.
