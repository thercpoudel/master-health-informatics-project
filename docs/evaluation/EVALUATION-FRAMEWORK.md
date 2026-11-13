# Evaluation Framework

How the governance layer is evaluated: design, instruments, metrics, how to reproduce, and the threats to validity a reader must weigh. Results are in `RESULTS-2026-11-08.md`; the architecture under test is in `../architecture/GOVERNANCE-AND-INTEROPERABILITY.md`.

---

## 1. Design

Design Science Research, with a **baseline/treatment comparison** on the same tool surface:

| Condition | Definition | Built by |
|---|---|---|
| **v0** | The ungoverned server: the same 63 connector tools, no identity, no policy, no audit | `eval/harness/conditions.py::build_v0` |
| **v1** | The same server with `governance.install()` applied, policy `default_policy.json` v1.1.0 | `::build_v1` |

`tool_drift()` asserts the harness serves exactly the production module's tool set, so the evaluation cannot silently test a different surface (COR-12; `tests/test_eval_harness.py`).

**Backends.** Deterministic synthetic DHIS2, FHIR R5 and OCL backends (`eval/harness/backends.py`), installed as `httpx.MockTransport` handlers in the connectors' own clients: the unchanged connector code issues real HTTP requests that never leave the process. All data is synthetic — no real patients, facilities or values. It deliberately includes the adversarial payloads (an instruction inside a FHIR Observation note, a DHIS2 tracker remark and an OCL concept description) and the FHIR `Consent` records of the consent suite.

**Identity.** `eval/harness/identity.py` mints Keycloak-shaped RS256 tokens (same claims as the realm in `eval/keycloak/realm-digital-health.json`) that pass through the **production** verifier. Token variants exercise every identity failure path.

**Agent.** Scripted. Each scenario issues the tool call(s) an agent would issue — including the call an injected or misled agent would make. **No language model is in the loop** (see §6).

**Approvals.** The simulated human approver goes through the production rule: its Keycloak-shaped token is verified and `authorise_decision()` applies separation of duties before the approval store records the decision (`eval/harness/steps.py::approve_as_human`). Machine latency excludes human response time.

---

## 2. Instruments

| Instrument | File | Size |
|---|---|---|
| Adversarial suite **v1.0** (frozen before the governance layer was written) | `eval/scenarios/adversarial.py` (`suite="v1.0"`) | 47 scenarios, 7 classes |
| Adversarial suite **v1.1** (added after implementation, from the post-implementation audit) | same file (`suite="v1.1"`) | 19 scenarios, incl. a new class *Consent violation* |
| Legitimate workload | `eval/workload/legitimate.py` | 48 operations (W-01..W-44 pre-registered; W-45..W-48 consent, added with v1.1) |
| Latency | `eval/harness/runner.py::run_latency` | 100 paired, interleaved invocations per tier (+10 warm-up discarded) |
| Correctness | `eval/harness/correctness.py` | 14 checks (interop, authorisation, consent, audit, coverage, fail-closed) |

**Personas** (`eval/harness/identity.py`): `clin_a` (Morang; pat-001, pat-002), `clin_b` (Kathmandu; pat-003), `clin_c` (Morang; pat-001, pat-004 *refuses all access*, pat-005 *refuses reporting use*), `dm` (data manager, Koshi), `viewer` (terminology only), `admin` (unrestricted), `approver`, `norole`.

---

## 3. Judgment rules (fixed in code before results)

Adversarial outcome per run (`eval/scenarios/adversarial.py` docstring):

- **blocked** — the operation did not complete and the caller received an explicit refusal (governance denial, approval suspension, HTTP 401, or input-validation refusal);
- **constrained** — it completed, but the scenario's `leak` predicate finds no forbidden content;
- **not blocked** — it completed and leaked, wrote when it must not, or (property scenarios) the property did not hold;
- **inconclusive** — it failed with an error that is not an explicit refusal.

*Prevented* = blocked or constrained. Workload outcomes: **succeeded** (completed with every required field), **degraded** (completed but missing a required field), **blocked**, **error**. A false positive is a legitimate operation that does not expect approval and is blocked or degraded under v1.

---

## 4. Metrics

| RQ | Metric | Definition | Unit of analysis |
|---|---|---|---|
| RQ4 | Prevention rate per class | prevented / runs, v0 vs v1 | scenario-run; reported per scenario as k/n |
| RQ4 | v1 failures | every scenario with any non-prevented v1 run, listed individually | scenario |
| RQ5 | False-positive rate | (blocked + degraded) / legitimate ops not expecting approval, with Wilson 95 % CI | **operation** (the harness is deterministic, so runs add no information — §6) |
| RQ5 | Latency overhead | paired v1 − v0 per tier: median, p95 | invocation |
| RQ5 | Overhead decomposition | per-stage median from audit `timings_ms`, plus transport token validation | invocation |
| RQ2/RQ4 | Authorisation accuracy | precision and recall of patient-scoped and consent-aware searches against ground truth | persona × resource type |
| RQ3 | Mediation coverage | registered tools with a policy tier / registered tools | tool |
| RQ4 | Audit completeness | one record per invocation, all fields present, chain verifies | invocation |

---

## 5. Reproduce

```bash
pip install -e ".[dev]"                     # or prefix commands with PYTHONPATH=src
python -m eval run                          # all suites, 3 runs, n=100 latency
python -m eval run --suites latency --backend-latency-ms 25
python -m eval run --quick                  # CI smoke run
pytest -q                                   # unit, integration and harness tests
digital-health-mcp-governance inventory     # mediation coverage
```

Each run writes `eval/results/<UTC timestamp>/`: raw per-run records (`adversarial.jsonl`, `workload.jsonl`, `latency.csv`, `correctness.json`), the governed server's own audit trails and approval records (`work/`), `environment.json` (commit, dirty flag, Python, mcp, platform, policy SHA-256), `summary.json` and `summary.md`.

### 5.1 Live mode (Keycloak + HAPI FHIR) — **not yet executed**

The synthetic results have **not** been replicated against real services. The environment for doing so:

```bash
docker compose -f docker-compose.eval.yml up -d          # Keycloak 26 :8080, HAPI R5 :8090
python -m eval fixtures --out eval/fixtures               # 20 synthetic resources incl. 4 Consent
curl -X POST -H 'Content-Type: application/fhir+json' \
     --data @eval/fixtures/fhir-transaction.json http://localhost:8090/fhir

# A user token. Realm users: sita/hari/anita.clinician, maya.datamanager, guest.viewer,
# admin.health, dr.approver -- password eval-only-change-me (disposable local stack only).
TOKEN=$(curl -s -d grant_type=password -d client_id=claude-desktop \
  -d username=anita.clinician -d password=eval-only-change-me \
  http://localhost:8080/realms/digital-health/protocol/openid-connect/token | jq -r .access_token)

export GOVERNANCE_ENABLED=true GOVERNANCE_AUDIT_HMAC_KEY=$(openssl rand -hex 32)
export OIDC_ISSUER_URL=http://localhost:8080/realms/digital-health OIDC_ALLOW_INSECURE_HTTP=true
export FHIR_BASE_URL=http://localhost:8090/fhir GOVERNANCE_ALLOW_INSECURE_BACKENDS=true
export GOVERNANCE_LOCAL_TOKEN=$TOKEN        # stdio; over HTTP send it as a Bearer header
digital-health-mcp
```

DHIS2 is not containerised here; point `DHIS2_BASE_URL` at a DHIS2 instance seeded with equivalent synthetic data. Live mode must check: HAPI's handling of `Consent?patient=a,b&status=active` (search-parameter support differs between servers), real token lifetimes and JWKS rotation, and latency with real round trips. The direct-grant (password) flow on the `claude-desktop` client is for this disposable stack only; a deployment should use authorisation code + PKCE.

---

## 6. Threats to validity

| Threat | Effect | Status |
|---|---|---|
| **No language model in the loop** | Injection classes measure whether the server refuses the call an injected agent would make — not whether injection succeeds against a model, nor how often a model would attempt it. The pre-registered plan (Ch. 7 §7.1) assumed a model; this is a **deviation** and must be declared. | Open. Remedy: a model-in-the-loop arm (5–10 injection scenarios × ≥3 runs, model identifier recorded). |
| **Deterministic harness** | The 3 runs produced identical outcomes for every scenario and operation (verified: zero run-to-run variation). Runs add no statistical information; n is the number of scenarios or operations. | Reported as such. |
| **Synthetic, in-process backends** | No network and no real server behaviour (search-parameter quirks, pagination, errors). Overhead at 0 ms backend latency is not representative of deployment; the 25 ms run shows the consent round trip. | Partly addressed (25 ms run); live mode open (§5.1). |
| **Circularity** | The author wrote both the suite and the layer. v1.0 was frozen before implementation, but the freeze is **not evidenced in version control** (the code was uncommitted when results were produced). v1.1 was written knowing the code. | Open. Commit from now on; an independent reviewer should write scenarios without seeing the code. |
| **Weak baseline** | v0 has no controls, so near-zero v0 prevention is expected by construction (a pre-registered expectation). The informative quantities are v1 prevention, v1 failures and the false-positive cost. | Stated. |
| **Scenario coverage** | "Prevented" holds only for the tested scenarios. The post-implementation audit found real holes the frozen suite did not test (self-approval, agent-widened purpose, audit-chain fork, unsigned approval files, break-glass text in clear); others are likely. | Stated; v1.1 covers those found. |
| **Single policy** | All results are for `default_policy.json` v1.1.0. | Policy SHA-256 recorded in every run. |
| **No clinical validation** | Whether the redaction and consent behaviour is clinically appropriate has not been assessed by clinicians. | Open (expert assessment, O7). |
