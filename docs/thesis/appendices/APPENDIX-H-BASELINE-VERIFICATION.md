# Appendix H — Baseline (v0) Source Inventory and Verification Record

**Purpose.** This appendix allows an examiner to independently verify the two claims on which the comparative evaluation rests: that the baseline artifact is as described in `06-PROTOTYPE-IMPLEMENTATION.md` §6.2–6.4, and that it contains none of the governance controls the thesis specifies. Every command below can be re-executed against the tagged commit, and the outputs shown are the outputs obtained.

**Verification performed:** September 21, 2026.

---

## H.1 Version under verification

| Item | Value |
|---|---|
| Repository | `mcp.digital-health` |
| Branch | `master` |
| Commit | `fd58001b65a861967e327e84afacf28caa4bb91e` |
| Short hash | `fd58001` |
| Commit date | 2026-08-02T21:09:04+05:45 |
| Commit message | "added the terminology service" |
| **Git tag** | **[To Be Completed — Week 1.** No tags exist in the repository at the time of verification. The baseline must be tagged before any governance code is written: `git tag -a v0-baseline -m "Baseline artifact for thesis evaluation" fd58001`**]** |
| Source lines (Python, `src/`) | 4,023 |
| Test lines (Python, `tests/`) | 643 |

**Note on tag timing.** `03-METHODOLOGY.md` §3.4.2 requires v0 to be frozen and tagged in Phase 1. At the date of this verification the tag does not yet exist. The commit hash above is therefore the authoritative identifier of the baseline, and the tag, once applied, must point at this commit and no other.

---

## H.2 Repository structure

```
src/digital_health_mcp/
├── __init__.py, __main__.py, server.py
├── dhis2/          config.py · client.py · tools/{system,metadata,analytics,tracker}.py
├── fhir/           config.py · client.py · tools/{system,search,crud,operations}.py
└── terminology/    config.py · client.py · cache.py · models.py · exceptions.py
                    tools/{system,organizations,sources,collections,concepts,
                           mappings,search,validation,translation,semantic}.py
                    prompts/ · resources/
```

---

## H.3 Tool inventory

**Command:**

```bash
grep -rn "@mcp.tool()" src | wc -l
```

**Output:** `61`

**Per connector:**

```bash
for d in dhis2 fhir terminology; do
  echo -n "$d: "; grep -rn "@mcp.tool()" src/digital_health_mcp/$d | wc -l
done
```

| Connector | Count |
|---|---:|
| dhis2 | 13 |
| fhir | 11 |
| terminology | 37 |
| **Total** | **61** |

### H.3.1 Complete inventory with tier assignment

Tiers are assigned per `04-REQUIREMENTS-AND-THREAT-ANALYSIS.md` §4.8.

| # | Tool | Module | Tier |
|---:|---|---|---|
| 1 | `dhis2_ping` | `dhis2/tools/system.py` | Probe |
| 2 | `dhis2_whoami` | `dhis2/tools/system.py` | Probe |
| 3 | `dhis2_api_overview` | `dhis2/tools/system.py` | T1 |
| 4 | `search_metadata` | `dhis2/tools/metadata.py` | T1 |
| 5 | `list_org_units` | `dhis2/tools/metadata.py` | T1 |
| 6 | `org_unit_children` | `dhis2/tools/metadata.py` | T1 |
| 7 | `list_data_sets` | `dhis2/tools/metadata.py` | T1 |
| 8 | `list_programs` | `dhis2/tools/metadata.py` | T1 |
| 9 | `get_analytics` | `dhis2/tools/analytics.py` | T1 |
| 10 | `get_analytics_raw` | `dhis2/tools/analytics.py` | T1 |
| 11 | `get_data_value_set` | `dhis2/tools/analytics.py` | T1 |
| 12 | `get_events` | `dhis2/tools/tracker.py` | T2 |
| 13 | `get_enrollments` | `dhis2/tools/tracker.py` | T2 |
| 14 | `fhir_ping` | `fhir/tools/system.py` | Probe |
| 15 | `fhir_capability_statement` | `fhir/tools/system.py` | T1 |
| 16 | `fhir_search` | `fhir/tools/search.py` | T2 |
| 17 | `fhir_read` | `fhir/tools/crud.py` | T2 |
| 18 | `fhir_create` | `fhir/tools/crud.py` | **T3** |
| 19 | `fhir_update` | `fhir/tools/crud.py` | **T3** |
| 20 | `fhir_patch` | `fhir/tools/crud.py` | **T3** |
| 21 | `fhir_delete` | `fhir/tools/crud.py` | **T3** |
| 22 | `fhir_validate` | `fhir/tools/operations.py` | T2 |
| 23 | `patient_everything` | `fhir/tools/operations.py` | T2 |
| 24 | `export_bundle` | `fhir/tools/operations.py` | T2 |
| 25 | `terminology_ping` | `terminology/tools/system.py` | Probe |
| 26 | `terminology_status` | `terminology/tools/system.py` | Probe |
| 27 | `terminology_version` | `terminology/tools/system.py` | Probe |
| 28 | `list_organizations` | `terminology/tools/organizations.py` | T0 |
| 29 | `get_organization` | `terminology/tools/organizations.py` | T0 |
| 30 | `list_sources` | `terminology/tools/sources.py` | T0 |
| 31 | `search_sources` | `terminology/tools/sources.py` | T0 |
| 32 | `get_source` | `terminology/tools/sources.py` | T0 |
| 33 | `list_collections` | `terminology/tools/collections.py` | T0 |
| 34 | `search_collections` | `terminology/tools/collections.py` | T0 |
| 35 | `get_collection` | `terminology/tools/collections.py` | T0 |
| 36 | `expand_collection` | `terminology/tools/collections.py` | T0 |
| 37 | `search_concept` | `terminology/tools/concepts.py` | T0 |
| 38 | `lookup_concept` | `terminology/tools/concepts.py` | T0 |
| 39 | `concept_details` | `terminology/tools/concepts.py` | T0 |
| 40 | `search_by_name` | `terminology/tools/concepts.py` | T0 |
| 41 | `search_by_code` | `terminology/tools/concepts.py` | T0 |
| 42 | `search_by_synonym` | `terminology/tools/concepts.py` | T0 |
| 43 | `search_by_language` | `terminology/tools/concepts.py` | T0 |
| 44 | `list_concept_versions` | `terminology/tools/concepts.py` | T0 |
| 45 | `find_mapping` | `terminology/tools/mappings.py` | T0 |
| 46 | `find_equivalent` | `terminology/tools/mappings.py` | T0 |
| 47 | `find_related` | `terminology/tools/mappings.py` | T0 |
| 48 | `find_parent` | `terminology/tools/mappings.py` | T0 |
| 49 | `find_children` | `terminology/tools/mappings.py` | T0 |
| 50 | `terminology_search` | `terminology/tools/search.py` | T0 |
| 51 | `validate_code` | `terminology/tools/validation.py` | T0 |
| 52 | `concept_exists` | `terminology/tools/validation.py` | T0 |
| 53 | `validate_mapping` | `terminology/tools/validation.py` | T0 |
| 54 | `translate_code` | `terminology/tools/translation.py` | T0 |
| 55 | `translate_concept` | `terminology/tools/translation.py` | T0 |
| 56 | `suggest_mapping` | `terminology/tools/semantic.py` | T0 |
| 57 | `suggest_standard_code` | `terminology/tools/semantic.py` | T0 |
| 58 | `semantic_similarity` | `terminology/tools/semantic.py` | T0 |
| 59 | `find_duplicate_concepts` | `terminology/tools/semantic.py` | T0 |
| 60 | `explain_mapping` | `terminology/tools/semantic.py` | T0 |
| 61 | `confidence_score` | `terminology/tools/semantic.py` | T0 |

**Tier totals:** Probe 6 · T0 37 · T1 10 · T2 7 · T3 4.

**Discrepancy recorded.** `04-…` §4.8 Table 4.8 lists T3 as 5 tools, comprising the four FHIR write tools plus `log_counselling_call` marked *(new)*. `log_counselling_call` does not exist in v0; it is the planned UC-D write path. The v0 T3 count is therefore **4**, and Table 4.8's count of 5 is a v1 target rather than a baseline figure. This should be clarified in the table caption.

---

## H.4 Resources and prompts

**Commands:**

```bash
grep -rn "@mcp.resource(" src | wc -l    # 5
grep -rn "@mcp.prompt()"  src | wc -l    # 7
```

| Type | Count | Locations |
|---|---:|---|
| Resources | 5 | `dhis2://system/info`, `dhis2://periods/relative`, `fhir://server/capabilitystatement`, `terminology://sources`, `terminology://sources/{owner}/{source_id}` |
| Prompts | 7 | `explore_instance`, `indicator_trend`, `explore_fhir_server`, `patient_summary` (server.py); 3 in `terminology/prompts/` |

**Correction required.** `06-PROTOTYPE-IMPLEMENTATION.md` §6.3 and `03-METHODOLOGY.md` §3.4.1 both state "4 resources and 6 prompts." The verified counts are **5 resources and 7 prompts**. Both locations should be corrected. The tool count of 61 is confirmed correct in both.

---

## H.5 Verification of absent governance controls

This is the central claim of the baseline: that the artifact contains no authorization layer, no policy decision point, no identity propagation, no audit capture, no consent evaluation, no response minimization, and no injection control.

**Command:**

```bash
for t in authoriz authoris policy audit identity consent redact minimis minimiz \
         oauth jwt principal rbac abac "acting user" scope; do
  n=$(grep -rniE "$t" src --include='*.py' | wc -l | tr -d ' ')
  printf "%-12s %s\n" "$t" "$n"
done
```

**Output:**

| Term | Occurrences | Interpretation |
|---|---:|---|
| `authoriz` | 5 | **All five are the HTTP `Authorization` request header or an error string.** See H.5.1 |
| `authoris` | 0 | — |
| `policy` | 0 | No policy concept exists in the source |
| `audit` | 0 | No audit capture of any kind |
| `identity` | 0 | No user or agent identity is represented |
| `consent` | 0 | No consent evaluation |
| `redact` | 0 | No redaction |
| `minimis` / `minimiz` | 0 | No response minimization |
| `oauth` | 0 | No OAuth or OIDC integration |
| `jwt` | 0 | No token validation |
| `principal` | 0 | No principal concept |
| `rbac` / `abac` | 0 | No access-control model |
| `acting user` | 0 | The acting human is not represented anywhere |
| `scope` | 5 | **All five are DHIS2/OCL query parameters, not authorization scope.** See H.5.2 |

### H.5.1 The five `authoriz` occurrences, in full

```
terminology/client.py:95:   headers["Authorization"] = f"Token {s.token}"
terminology/client.py:175:  f"OCL authentication/authorization failed ({code}). Nepal OCL "
terminology/exceptions.py:25: """Authentication or authorization failed (401 / 403).
dhis2/client.py:51:         headers["Authorization"] = f"ApiToken {s.pat}"
fhir/client.py:74:          headers["Authorization"] = f"Bearer {s.token}"
```

Three are the outbound HTTP header carrying the server's own backend credential. Two are error text describing a rejection *by the backend*. **None is an authorization decision made by the MCP server.** The word appears in the source; the control does not.

### H.5.2 The five `scope` occurrences, in full

```
terminology/tools/sources.py:25:      org_id: optional organization id to scope to (e.g. 'IHIMS'). Leave
terminology/tools/concepts.py:8:      All searches use OCL's real search API. Source-scoped searches are issued
terminology/tools/concepts.py:57:     "scope": source or "all sources",
terminology/tools/collections.py:24:  org_id: optional organization id to scope to (e.g. 'IHIMS').
dhis2/tools/tracker.py:20:            org_unit: org unit UID to scope the query.
```

All five describe **query narrowing** — which organization or source to search within. None describes an authorization scope constraining what a caller is permitted to reach. This distinction matters: a reader searching the source for "scope" would find hits and might wrongly conclude that scoping exists.

### H.5.3 Logging

```bash
grep -rniE "logger|logging" src --include='*.py'
```

**Output:** four occurrences, all in `terminology/client.py` — one `import logging`, one `getLogger`, one `logger.debug` recording an HTTP attempt, one `logger.warning` recording a retry on a 5xx response.

**There is one logger in the entire codebase and it exists to report HTTP retries.** No invocation is recorded. No denial is recorded, because no denial is possible.

### H.5.4 Conclusion

The claim in `06-PROTOTYPE-IMPLEMENTATION.md` §6.5 — that a search for authorization, audit, identity, consent, redaction, and policy terms returns only an HTTP retry logger — is **verified**. Components ①, ②, ④, ⑦ and ⑧ of the proposed architecture are wholly absent from v0. Component ③ exists only as argument pattern validation. Component ⑤ exists only as a single static credential per connector.

---

## H.6 Security controls that *are* present

The baseline is not a strawman, and misrepresenting it would invalidate the comparison. These controls exist and were verified by reading the source.

| Control | Location | Verified |
|---|---|---|
| Path-segment validation against SSRF and traversal | `dhis2/client.py:20,29`; `fhir/client.py:23,32`; `terminology/client.py:47,58` | Yes — three independent implementations with connector-appropriate patterns |
| Off-host absolute-URL refusal | `terminology/client.py:_guard_absolute` | Yes |
| `OperationOutcome`-aware error surfacing | `fhir/client.py:_operation_outcome_detail` | Yes |
| Typed exception hierarchies | `terminology/exceptions.py`; `DHIS2Error`; `FHIRError` | Yes |
| Environment-only credentials; `.env` git-ignored | `*/config.py`; `.gitignore:1` | Yes |
| Non-root container | `Dockerfile` — `useradd --create-home --uid 1000 mcp; USER mcp` | Yes |
| TLS by default, override explicit | `*_VERIFY_SSL` defaults true | Yes |
| DHIS2 and terminology connectors define no write tools | Verified by the inventory in H.3.1 | Yes |

**The instructive observation, restated.** The author was demonstrably attentive to security: SSRF was identified and hardened across all three clients, credentials were handled correctly, and the container was hardened. And none of the controls this thesis specifies were built. This is evidence for the thesis's central claim, obtained without constructing a strawman, and is reported in §8.2 as a finding.

---

## H.7 Build and test status at the baseline commit

**Commands and outputs:**

```bash
$ python -m pytest -q
69 passed, 1 warning in 0.75s

$ python -m ruff check .
All checks passed!
```

| Item | Value |
|---|---|
| Tests passing | 69 of 69 |
| Lint | Clean |
| Test scope | Configuration parsing, cache behavior, OCL client pagination, retry, error mapping, cache-hit suppression, path-safety guards, import graph |
| Test scope **not** covered | No integration tests against any live backend; no evaluation harness |
| CI | `.github/workflows/ci.yml` runs ruff and pytest on Python 3.10 and 3.12 |
| **CI defect** | The workflow triggers on `push: branches: [main]`, but the repository branch is `master`. **CI has therefore never run on push.** To be corrected in Week 1 |
| Dependency pin | `mcp>=1.2.0,<2.0`; version installed at verification: **1.29.0** |
| Python at verification | 3.14.3 |

---

## H.8 Reproducing this verification

```bash
git clone <repository>
cd mcp.digital-health
git checkout fd58001            # or: git checkout v0-baseline
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q && ruff check .
grep -rn "@mcp.tool()" src | wc -l
for t in authoriz policy audit identity consent redact minimis oauth jwt rbac abac; do
  printf "%-12s %s\n" "$t" "$(grep -rniE "$t" src --include='*.py' | wc -l | tr -d ' ')"
done
```
