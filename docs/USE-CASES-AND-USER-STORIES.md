# Digital Health Platform — Use Cases & User Stories

**Scope:** Digital Health MCP Server · DHIS2 Counselling Programme · Amakomaya FHIR ecosystem · Nepal OCL terminology
**Date:** 14 August 2026
**Method:** extracted from source code, live DHIS2 metadata (`health.dhis2mis.org`, DHIS2 2.41.3.1), FHIR IG source, and companion repositories. Nothing here is invented — every capability is traced to an artefact.

---

# PART 0 — READ THIS FIRST: THREE SECURITY FINDINGS

Found while surveying the system. These outrank every backlog item below.

### 🔴 F1 · Production admin credentials in plaintext, in a desktop config file

`~/Library/Application Support/Claude/claude_desktop_config.json` holds the **`admin` username and password for `health.dhis2mis.org`** in cleartext — an instance carrying **19,699 enrolled counselees** with names, phone numbers, addresses, GPS coordinates, HIV/TB status and obstetric histories.

That file is unencrypted, backed up by Time Machine and iCloud, readable by any process running as your user, and routinely pasted into support threads.

**Do:** create a dedicated DHIS2 service account with read-only access scoped to the org units and programmes the MCP actually needs; move the secret out of the config into the OS keychain or an env file with `600` permissions; rotate the current admin password; audit `/api/audits` for what that account has done.

### 🔴 F2 · The MCP runs as `admin`

Superuser rights for a tool whose implemented DHIS2 surface is entirely read-only (`get_events`, `get_enrollments`, `get_analytics` — there is no tracker write path in the code). A prompt-injection in any fetched content, or a bug, has full metadata-and-data write authority it never needs.

**Do:** least-privilege service account. This is a ten-minute change that removes an entire class of risk.

### 🟡 F3 · FHIR endpoint is the public HAPI test server

`FHIR_BASE_URL=http://hapi.fhir.org/baseR5` — a **public, unauthenticated, world-readable sandbox**, over plain HTTP.

If any real Nepali patient data has ever been written there through `fhir_create` / `fhir_update`, that is a personal-health-data breach with no access control and no deletion guarantee.

**Do:** confirm whether real data was ever written. If yes, treat as an incident. Point the MCP at a controlled FHIR server over TLS for anything but sandbox demos.

> The rest of this document assumes these are fixed. Everything below builds on a platform that currently authenticates as a superuser with a plaintext password.

---

# PART 1 — WHAT EXISTS TODAY

## 1.1 Digital Health MCP Server

Python 3.10+, FastMCP, three **independent coexisting connectors**, ~61 tools. Registered in Claude Desktop as `digital-health`.

| Connector | Tools | Surface |
|---|---:|---|
| **DHIS2** | 13 | `dhis2_ping` · `dhis2_whoami` · `dhis2_api_overview` · `search_metadata` · `list_org_units` · `org_unit_children` · `list_data_sets` · `list_programs` · `get_analytics` · `get_analytics_raw` · `get_data_value_set` · `get_events` · `get_enrollments` |
| **FHIR R5** | 11 | `fhir_ping` · `fhir_capability_statement` · `fhir_search` · `fhir_read` · `fhir_create` · `fhir_update` · `fhir_patch` · `fhir_delete` · `fhir_validate` · `patient_everything` · `export_bundle` |
| **Terminology (Nepal OCL)** | 37 | system 3 · organizations 2 · sources 3 · collections 4 · concepts 8 · search 1 · mappings 5 · translation 2 · validation 3 · semantic 6 |

**Also implemented:** name→UID resolution so users never touch identifiers · resources (`system/info`, CapabilityStatement, terminology sources) · prompts (`explore_instance`, `indicator_trend`, `explore_fhir_server`, `patient_summary`, `map_local_to_standard`, `translate_between_systems`) · PAT and basic auth · self-signed cert override · `MCP_TRANSPORT` stdio/HTTP · non-root Docker · path-traversal/SSRF allow-list hardening · ruff + pytest + GitHub Actions CI.

**Deliberately absent:** any DHIS2 **write** path. Tracker is read-only.

## 1.2 DHIS2 Counselling Programme — the operational core

`Counseling` · `F9Jrba2BHsJ` · `WITH_REGISTRATION` · created 2024-03-31 · **version 58** · last updated 2026-05-25

| | |
|---|---|
| **Enrolled tracked entities** | **19,699** |
| **Org units** | Aamakomaya (L6) · Basbariya RM · Chandranagar RM (L4) · Counselor (L2) |
| **Sharing** | `Counselor` user group (r/w data) · One Heart Worldwide (r/w data) · **public: none** |
| **Structure** | 18 attributes · 5 stages · 160 data elements · 27 programme indicators · 39 programme rule variables · 3 sections |

### The five stages

```
① Counseling                    non-repeatable · 96 DEs
   socio-demographics · anthropometry · obstetric history · ANC protocol
   adherence (iron / TD / albendazole) · smoking · 3-generation chronic
   disease matrix (self / maternal / paternal × cancer, asthma, pneumonia,
   diabetes, heart, hypertension, HIV, TB, thyroid, kidney) · disability
   · call logistics · acquisition source · referral to Thapathali Prasuti
   · PRAMS score · SORS score · WHO Risk Score

② Stage: Follow Up              REPEATABLE · 26 DEs
   weight/height · last checkup · protocol-wise iron/TD/albendazole ·
   called by mother or midwife · health condition · free-text suggestion ·
   consent to call again · consent to speak to husband · clinical checks
   (fetal heart rate, uterus height, weight, USG) · miscarriage

③ Call Details                  REPEATABLE · 3 DEs
   call status · call remarks (LONG_TEXT) · reschedule date

④ सुत्केरी जाँच / नवजात शिशु      non-repeatable · 33 DEs
   postnatal + newborn: bleeding · iron/calcium · postpartum blues ·
   postpartum symptoms · family planning method · breastfeeding · cord
   infection · kajal use · baby weight · timely vaccination · BCG ·
   jaundice · birth defects (Down syndrome, cleft lip/palate,
   hypospadias, hydrocephalus, anencephaly)

⑤ प्रसुती गृहको सेवाहरु            REPEATABLE · 2 DEs
   Prasuti Griha online ticket · description
```

### What the indicator set reveals about intent

27 programme indicators, and their shape is informative:

- `Counselling - Counselee with in self stay and husband is in abroad` — **migration is already an operational category, not an aspiration**
- `Counselling - Counselee with in laws care giver` — family structure is tracked
- 18 indicators forming an **ethnicity × age-band matrix** (6 ethnicities × 3 bands) — equity disaggregation is already designed in
- `Not Counseled Yet (cumulative)` · `Total Number of Clients Counseled (new*)` — a **worklist/backlog concept already exists in the data model**

## 1.3 Amakomaya FHIR ecosystem

**`ig-fhir-amakomaya`** — 16 profiles: `Appointment` `Binary` `Communication` `Consent` `DocumentReference` `Encounter` `HealthcareService` `Immunization` `Location` `MedicationDispense` `Observation` `Organization` `Patient` `Person` `RelatedPerson` `Task`.
CodeSystems: ApplicationMode · Locations · **TeleCallConsent**. ConceptMaps: AdministrativeGender · YesNo.
NamingSystems: **AMK Counselling ID** · Health ID · National ID · NHFR · Telecom · Tokha BHSC ID.
Invariants: date-format regex · require-element-OR · string-length.

**`mcp.amakomaya.com`** — single-tool mother-facing MCP: phone + Keycloak password → OAuth2/OIDC → **JWKS signature/expiry/issuer verification** → `Patient?identifier=<system>|<phone>` → `$everything` → plain-language summary (EDD, gestational age, ANC history, next appointment).

**`recommendation.amakomaya.com`** — FastAPI, `GET /api/v1/recommendation/{patient_id}`, `$everything` → rule-based engine → frontend JSON. **Raw FHIR never exposed.** Clinical disclaimer carried in every response.

**Wider ecosystem:** `web.amakomaya.com` (CounsellingAppointment) · `map.amakomaya.com` (recommendationRules) · `identity.amakomaya.com` (Keycloak) · `ml-amakomaya` · `fhir-dhis2-plugin` · `dhis2-fhir-dhis2` · `openfn-ehmis` · `data-exchange-app` · `client-fhir-app-sdk` · `fhir-patient-portal` · `fhir-form-renderer` · `ig-fhir-ihmis` · `dhis2-eRecord-monitor`.

---

# PART 2 — GAP ANALYSIS

What the artefacts **imply** but do not yet do. These generate most of the backlog.

| # | Gap | Evidence it is intended |
|---|---|---|
| **G1** | **No counselling-domain MCP tools.** The MCP speaks DHIS2 generically; it knows nothing about counselling worklists, call outcomes or follow-up due dates | A 19,699-enrollee programme is the main workload the MCP sits next to |
| **G2** | **No DHIS2 write path.** A counsellor cannot log a call through the assistant | `Call Details` stage is repeatable and exists precisely to be appended to |
| **G3** | **Risk scores are stored but inert.** PRAMS, SORS and WHO Risk Score are data elements; nothing computes, ranks or triages on them | Three separate scores were deliberately added to stage ① |
| **G4** | **DHIS2 ⇄ FHIR identity is unlinked.** No tool maps a Counselling TEI to a FHIR Patient | `NamingSystem-amk-counselling-id.fsh` exists for exactly this |
| **G5** | **Consent is modelled but not enforced.** `Consent` profile and `TeleCallConsentCS` exist; stage ② asks "Can I call next time?" and "Can I talk to your husband?" — no system reads those before a call | Both the FHIR CodeSystem and the DHIS2 data elements exist |
| **G6** | **Terminology is not applied to counselling data.** 37 OCL tools; the 160 counselling data elements are unmapped free-text/optionSets | `translate_code`, `validate_code`, `map_local_to_standard` all built |
| **G7** | **No de-identified export path** for research or donor reporting | 19,699 records; no safe extract |
| **G8** | **Duplicated newborn block** across stages ① and ④ (baby DOB, breastfeeding, cord infection, kajal, weight, vaccine, birth defects, disability) | Same DE names in both stages |
| **G9** | **18 ethnicity×age indicators** hand-maintained where category disaggregation would do | Combinatorial naming pattern |
| **G10** | **Acquisition source captured, never analysed** — "How did you connect to Aamakomaya?" sits in two stages | Field exists in ① and ② |
| **G11** | **Diaspora mothers unmodelled.** Counselling case records show mothers calling from Japan; org unit hierarchy is Nepal-only | Live case notes (14 Aug 2026 batch); `husband is in abroad` indicator exists but not *mother* abroad |
| **G12** | **No audit surface** for who read which patient record through the MCP | Any AI-mediated access to 19,699 health records needs this |

---

# PART 3 — USE CASES

Grouped by domain. Each carries actors, preconditions, trigger, main flow, and what it depends on.

## Domain A — Counselling operations

### UC-01 · Build today's call worklist
**Actors:** Counsellor · **Systems:** DHIS2, MCP
**Trigger:** counsellor starts a shift
**Flow:** assistant queries enrollments where follow-up is due, call status is pending, or reschedule date ≤ today → ranks by risk score and gestational urgency → returns a prioritised list with name, contact, last contact, and reason for call.
**Depends on:** G1, G3 · **Value:** replaces manual DHIS2 line-list filtering

### UC-02 · Log a counselling call
**Actors:** Counsellor
**Flow:** counsellor dictates or types the outcome → assistant maps it to the `Call Details` stage (status, remarks, reschedule) → validates → writes the event → confirms.
**Depends on:** G2 · **Note:** requires a write-scoped service account, not `admin`

### UC-03 · Reschedule an unreachable client
**Actors:** Counsellor
**Flow:** call not answered → assistant records status, sets reschedule date per policy, checks the alternative phone number and "suggested timing for calling" fields, and proposes the next slot.

### UC-04 · Pre-call briefing
**Actors:** Counsellor
**Flow:** before dialling, assistant summarises the counselee: gestational age from LMP, last contact and what was discussed, outstanding protocol items (iron / TD / albendazole), flagged conditions, family structure, and **consent status for calling and for speaking to the husband**.
**Depends on:** G5 · **Value:** the single highest-frequency use case in the system

### UC-05 · Capture a follow-up encounter
**Actors:** Counsellor
**Flow:** append to the repeatable `Stage: Follow Up` — weight, protocol adherence, health condition, free-text suggestion, clinical checks performed, consent to call again.

### UC-06 · Postnatal and newborn assessment
**Actors:** Counsellor
**Flow:** on notification of delivery, open stage ④; capture bleeding, iron/calcium, postpartum blues and symptoms, family planning method, breastfeeding, cord condition, kajal practice, baby weight, BCG and timely vaccination, jaundice, birth defects.

### UC-07 · Refer to Thapathali Prasuti Griha
**Actors:** Counsellor · Facility
**Flow:** referral criteria met → record referral, raise a Prasuti Griha online ticket (stage ⑤), and hand over a structured summary.

### UC-08 · Escalate to a specialist
**Actors:** Counsellor → Obstetrician
**Flow:** midwife-level counselling insufficient → package the case (history, risk scores, current findings) → route to a specialist → record the outcome.
**Note:** mirrors the NESOG partnership model — **not yet a confirmed partnership**

### UC-09 · Supervisor caseload review
**Actors:** Counselling supervisor
**Flow:** review per-counsellor volume, call-status mix, overdue follow-ups, and unresolved high-risk cases.

### UC-10 · Detect a lapsed counselee
**Actors:** Supervisor
**Flow:** identify enrollees with no contact in N weeks who are not closed, and propose re-engagement.

## Domain B — Risk detection and clinical safety

### UC-11 · Compute and rank risk
**Actors:** System · Counsellor
**Flow:** derive PRAMS, SORS and WHO Risk Score from captured data; surface the drivers, not just the number.
**Depends on:** G3 · **Blocked by:** scoring rules are not in the codebase — **[TO CONFIRM: where are these defined?]**

### UC-12 · Danger-sign triage
**Actors:** Counsellor
**Flow:** presenting symptoms → assistant checks them against a danger-sign rule set → returns advice level (self-care / same-day facility / emergency) with the escalation threshold stated explicitly.
**Note:** the ODESS analysis found danger-sign counselling in only 182 of 2,068 conversations. This use case is the direct remedy.

### UC-13 · Chronic-condition flagging across three generations
**Actors:** Counsellor
**Flow:** the self/maternal/paternal disease matrix already collected → surface hereditary and current risk at the point of counselling instead of leaving it inert in the record.

### UC-14 · Protocol adherence gap detection
**Actors:** Counsellor
**Flow:** compare iron / TD / albendazole / ANC-visit status against national protocol for gestational age → list what is overdue.

### UC-15 · No-ANC-by-20-weeks alert
**Actors:** Counsellor · Programme manager
**Flow:** the `No ANC by 20 weeks` data element already exists → turn it into an active worklist rather than a retrospective field.

### UC-16 · Miscarriage and loss handling
**Actors:** Counsellor
**Flow:** record the loss, suppress routine pregnancy follow-ups immediately, and switch to a bereavement-appropriate pathway.
**Note:** `Counsel-Followup-Miscarriage` exists. Automated ANC reminders to a woman who has miscarried are a serious harm; this is a safety requirement, not a feature.

## Domain C — Mother-facing services

### UC-17 · Mother reads her own record
**Actors:** Mother · **Status: IMPLEMENTED** in `mcp.amakomaya.com`
**Flow:** phone + password → verified token → her own FHIR record → plain-language summary.

### UC-18 · Mother asks a question about her pregnancy
**Actors:** Mother
**Flow:** natural-language question answered from her own record plus approved content, with a clear boundary: information, not diagnosis, and an explicit "call a midwife / go now" threshold.

### UC-19 · Personalised recommendations
**Actors:** Mother · **Status: IMPLEMENTED** in `recommendation.amakomaya.com`

### UC-20 · Mother books or reschedules an appointment
**Actors:** Mother
**Depends on:** `Appointment` profile + `CounsellingAppointment` page — both exist

### UC-21 · Family member accesses with consent
**Actors:** Husband / mother-in-law
**Flow:** `RelatedPerson` + `Consent` gate a scoped view.
**Note:** all three artefacts exist; the enforcement does not. Content addressed to family after 28 weeks is a documented Amakomaya design principle since 2012.

### UC-22 · Diaspora mother, foreign health system
**Actors:** Mother abroad
**Flow:** serve a mother in Japan/Gulf: no Nepali org unit, foreign provider, timezone-aware callback, no assumption of Nepali facility referral.
**Depends on:** G11 · **Evidence:** live counselling records show this is already happening

## Domain D — Interoperability and terminology

### UC-23 · Map counselling data elements to standards
**Actors:** Terminology lead
**Flow:** for each of the 160 DEs, find SNOMED CT / ICD-11 equivalents in Nepal OCL, validate, and record the mapping.
**Depends on:** G6 · **Status:** all 37 tools exist; zero mappings applied

### UC-24 · Validate a code before write
**Actors:** Integrator · **Tools:** `validate_code`, `concept_exists`

### UC-25 · Translate between coding systems
**Actors:** Integrator · **Tools:** `translate_code`, `find_equivalent`, `validate_mapping`

### UC-26 · Nepali-language concept lookup
**Actors:** Counsellor · **Tools:** `search_by_language`, `search_by_synonym`
**Value:** counselling notes are written in mixed English and Romanised Nepali — this is the tool that makes them machine-readable

### UC-27 · Link a Counselling TEI to a FHIR Patient
**Actors:** Integrator
**Flow:** resolve identity across DHIS2 and FHIR using the AMK Counselling ID NamingSystem.
**Depends on:** G4 · **This is the keystone integration.** Without it the two halves of the platform are separate systems that happen to share an owner.

### UC-28 · Push counselling events into the national HMIS
**Actors:** Programme manager · MoHP
**Flow:** aggregate counselling activity into HMIS-conformant reporting.

### UC-29 · Ingest facility data into the counselling record
**Actors:** System
**Flow:** ANC visits recorded at a facility appear in the counsellor's view, so she is not asking a woman questions the system already knows.

## Domain E — Analytics, M&E and reporting

### UC-30 · Programme dashboard in natural language
**Actors:** Programme manager · **Tools:** `get_analytics` + `indicator_trend` — **IMPLEMENTED**

### UC-31 · Equity disaggregation
**Actors:** M&E lead
**Flow:** report reach and outcomes by ethnicity × age band, and by living arrangement (with in-laws, self-stay with husband abroad).
**Note:** the 18-indicator matrix already computes this; G9 suggests replacing it with proper disaggregation

### UC-32 · Counselling content analysis
**Actors:** M&E lead · Researcher
**Flow:** classify free-text call remarks and follow-up suggestions by topic; find both what is said and **what is never said**.
**Provenance:** this is the ODESS keynote method, generalised — 2,068 notes read, three topics dominant, danger signs at 182, mental health 41, family planning 12

### UC-33 · Acquisition-channel analysis
**Actors:** Programme manager
**Flow:** analyse "How did you connect to Aamakomaya?" — TikTok, referral, FCHV, app.
**Depends on:** G10 · **Evidence:** a live case shows a high-risk Rh-negative mother arriving via TikTok livestream

### UC-34 · Retention and return-contact metric
**Actors:** M&E lead
**Flow:** count mothers who initiate contact again — the strongest available evidence that the relationship, not the content, is the product.

### UC-35 · Donor and board reporting pack
**Actors:** Programme manager
**Flow:** generate a period report separating reach / engagement / behaviour / outcome / equity, with figures never blended across levels.

### UC-36 · Cohort follow-through
**Actors:** Researcher
**Flow:** trace a cohort from enrolment through ANC, delivery, postnatal and newborn outcome.

## Domain F — Governance, safety and administration

### UC-37 · Consent-gated access
**Actors:** System
**Flow:** check TeleCallConsent before any outbound contact; check `RelatedPerson` consent before family disclosure.
**Depends on:** G5 · **Compliance-critical**

### UC-38 · De-identified research export
**Actors:** Researcher · **Depends on:** G7

### UC-39 · Access audit trail
**Actors:** Data protection officer
**Flow:** who — human or assistant — read which record, when, and why.
**Depends on:** G12

### UC-40 · Data quality monitoring
**Actors:** Data manager
**Flow:** completeness by stage and field, duplicate detection, orphaned enrollments, the 38%-uncategorised problem seen in the counselling dataset.

### UC-41 · Metadata change control
**Actors:** Administrator
**Flow:** the programme is at **version 58** with no visible change log. Track and review metadata changes.

### UC-42 · Least-privilege service accounts
**Actors:** Administrator · **Depends on:** F1, F2 · **Do this first**

---

# PART 4 — USER STORIES

Format: `As a <role>, I want <capability>, so that <outcome>.`
Priority: **M** must · **S** should · **C** could · **W** won't (this cycle)
Every story carries acceptance criteria. Stories are sized to be independently shippable.

## EPIC 1 — Secure the platform *(blocks everything else)*

| ID | Story | Pri |
|---|---|---|
| **US-001** | As an **administrator**, I want the MCP to authenticate with a dedicated least-privilege service account, so that an AI-mediated tool never holds superuser rights over 19,699 patient records. **AC:** service account created; scoped to required org units + programmes; read-only unless a write story is live; `admin` no longer used by any MCP; verified via `dhis2_whoami`. | **M** |
| **US-002** | As an **administrator**, I want credentials read from the OS keychain or a `600`-permission env file rather than a plaintext JSON config, so that secrets are not backed up to iCloud or pasted into support threads. **AC:** no secret in `claude_desktop_config.json`; documented in README; startup fails loudly with a clear error if the secret is absent. | **M** |
| **US-003** | As an **administrator**, I want the current admin password rotated and prior use audited, so that I know whether the exposed credential was misused. **AC:** password rotated; `/api/audits` reviewed for the account; findings written up. | **M** |
| **US-004** | As a **data protection officer**, I want confirmation of whether real patient data was ever written to the public HAPI test server, so that I can determine if a breach occurred. **AC:** `fhir_search` audit of the endpoint for Nepali identifiers; written determination; incident process triggered if positive. | **M** |
| **US-005** | As an **administrator**, I want the FHIR connector to refuse plain HTTP for any non-sandbox base URL, so that patient data is never sent unencrypted. **AC:** `http://` rejected unless `FHIR_ALLOW_INSECURE=true`; documented; test covers it. | **M** |
| **US-006** | As a **data protection officer**, I want every MCP tool call touching patient data logged with actor, resource, timestamp and purpose, so that AI-mediated access is auditable. **AC:** structured audit log; patient identifiers hashed; retention policy set; log tested for tool calls across all three connectors. | **M** |
| **US-007** | As an **administrator**, I want a read-only mode flag, so that I can run the MCP in analysis contexts with no write capability at all. **AC:** `MCP_READ_ONLY=true` disables `fhir_create/update/patch/delete` and any future DHIS2 writes; refusal message is explicit. | **S** |

## EPIC 2 — Counselling worklist and call logging

| ID | Story | Pri |
|---|---|---|
| **US-010** | As a **counsellor**, I want today's prioritised call list, so that I start work without hand-filtering DHIS2. **AC:** returns enrollees with follow-up due, pending call status, or reschedule ≤ today; sorted by risk then gestational urgency; shows name, contact, last contact date, reason; ≤3s for 20k enrollments. | **M** |
| **US-011** | As a **counsellor**, I want a one-screen briefing before I dial, so that I do not ask a woman questions the system already knows. **AC:** gestational age from LMP; last contact + topic; outstanding protocol items; flagged conditions; family structure; **consent status**; alternative number; suggested calling time. | **M** |
| **US-012** | As a **counsellor**, I want to log a call outcome by describing it in plain language, so that documentation costs seconds not minutes. **AC:** writes to `Call Details`; status from the option set; remarks stored verbatim; reschedule date set; write is idempotent; failure surfaces the DHIS2 error, never a silent drop. | **M** |
| **US-013** | As a **counsellor**, I want unanswered calls handled in one step, so that the retry policy is applied consistently. **AC:** status set; reschedule computed per policy; alternative number surfaced; attempt count incremented. | **M** |
| **US-014** | As a **counsellor**, I want to append a follow-up encounter, so that the longitudinal record stays complete. **AC:** writes to repeatable `Stage: Follow Up`; validates against the stage's option sets; supports partial completion. | **M** |
| **US-015** | As a **counsellor**, I want structured capture of the postnatal/newborn assessment, so that stage ④ is completed consistently. **AC:** all 33 DEs reachable; conditional prompting (birth-defect detail only when a defect is indicated); baby DOB validated against LMP. | **S** |
| **US-016** | As a **counsellor**, I want to raise a Prasuti Griha referral ticket, so that referral is an action rather than a note. **AC:** writes stage ⑤; produces a structured handover summary; referral is retrievable later. | **S** |
| **US-017** | As a **counsellor**, I want my free-text suggestion captured verbatim **and** auto-classified, so that the note is both a clinical record and analysable data. **AC:** verbatim text always preserved; suggested topic tags returned for confirmation; counsellor can override; classification never overwrites text. | **S** |
| **US-018** | As a **counselling supervisor**, I want caseload and overdue views per counsellor, so that I can balance workload. **AC:** volume, status mix, overdue count, unresolved high-risk count, by counsellor and period. | **S** |
| **US-019** | As a **counsellor**, I want the interface to accept mixed English and Romanised Nepali, so that I write the way I actually speak. **AC:** free text accepted unchanged; classification handles both; no forced translation at point of care. | **S** |

## EPIC 3 — Risk, triage and clinical safety

| ID | Story | Pri |
|---|---|---|
| **US-020** | As a **counsellor**, I want the PRAMS / SORS / WHO risk scores computed and explained, so that I know *why* a woman is high-risk. **AC:** scores computed from captured data; contributing factors listed; recomputed on new data; **blocked until scoring rules are located — see [TO CONFIRM] below**. | **M** |
| **US-021** | As a **counsellor**, I want danger-sign triage support during a call, so that the most life-relevant conversation stops being the rarest. **AC:** symptom input returns advice level (self-care / same-day / emergency); **an explicit escalation threshold is always stated**; clinically reviewed rule set; every use logged. | **M** |
| **US-022** | As a **counsellor**, I want two mandatory danger-sign questions on every call, so that coverage does not depend on memory. **AC:** questions cannot be skipped without recording a reason; adds ≤30 seconds; answers stored discretely for measurement. | **M** |
| **US-023** | As a **counsellor**, I want protocol gaps listed automatically, so that overdue iron / TD / albendazole / ANC surfaces without me computing gestational weeks. **AC:** compares against national protocol by gestational age; lists what is overdue and by how long. | **M** |
| **US-024** | As a **programme manager**, I want an active `No ANC by 20 weeks` worklist, so that a retrospective field becomes an intervention. **AC:** daily list; entry and exit criteria defined; outcome tracked. | **S** |
| **US-025** | As a **counsellor**, I want recording a miscarriage to immediately suppress pregnancy follow-ups, so that no bereaved woman receives an ANC reminder. **AC:** all scheduled pregnancy prompts cancelled on record; pathway switches to bereavement; **regression test required**; supervisor notified. | **M** |
| **US-026** | As a **counsellor**, I want the three-generation disease matrix surfaced at point of care, so that collected history informs the conversation. **AC:** self/maternal/paternal conditions shown compactly; hereditary-risk conditions highlighted. | **S** |
| **US-027** | As an **obstetrician**, I want to receive a structured escalation package, so that I can advise without re-taking the history. **AC:** history, risk scores, current findings, question asked; response recorded against the enrollment. | **C** |

## EPIC 4 — Mother-facing

| ID | Story | Pri |
|---|---|---|
| **US-030** | As a **mother**, I want to read my own record in plain language using my phone number and password. **AC:** **IMPLEMENTED** — maintain JWKS verification; add rate limiting; add access logging. | **M** |
| **US-031** | As a **mother**, I want to ask questions about my pregnancy and get answers grounded in my own record, so that advice fits my situation. **AC:** answers cite her own data; refuses diagnosis; always states when to seek care; Nepali and English; clinically reviewed content only. | **S** |
| **US-032** | As a **mother**, I want to book or reschedule a counselling appointment. **AC:** writes a FHIR `Appointment`; confirms in her language; reflected in the counsellor's worklist. | **S** |
| **US-033** | As a **mother abroad**, I want support that does not assume I am in Nepal, so that the service works from Japan or the Gulf. **AC:** country captured; callbacks in her local time; no Nepali-facility referral assumed; foreign-provider guidance. | **S** |
| **US-034** | As a **husband or mother-in-law**, I want consented access to a scoped view, so that I can support her appropriately. **AC:** `RelatedPerson` + `Consent` enforced; scope limited; access logged; mother can revoke at any time. | **C** |
| **US-035** | As a **mother**, I want to withdraw consent for calls at any time, so that contact remains my choice. **AC:** revocation honoured immediately across all outbound channels; recorded as a `Consent` resource; verified by test. | **M** |

## EPIC 5 — Interoperability and terminology

| ID | Story | Pri |
|---|---|---|
| **US-040** | As an **integrator**, I want a Counselling TEI resolvable to its FHIR Patient and back, so that the two halves of the platform are one system. **AC:** uses AMK Counselling ID NamingSystem; bidirectional; unmatched and ambiguous cases returned explicitly, never guessed. | **M** |
| **US-041** | As a **terminology lead**, I want the 160 counselling data elements mapped to SNOMED CT / ICD-11 via Nepal OCL, so that counselling data is comparable outside Amakomaya. **AC:** mapping register with confidence per mapping; unmapped items listed; validated with `validate_mapping`. | **S** |
| **US-042** | As an **integrator**, I want codes validated before write, so that invalid data never enters the record. **AC:** `validate_code` on write paths; rejection explains which code failed and why. | **S** |
| **US-043** | As a **counsellor**, I want to look up a clinical concept in Nepali, so that terminology works in the language of care. **AC:** `search_by_language` / `search_by_synonym`; Devanagari and Romanised input. | **S** |
| **US-044** | As a **programme manager**, I want counselling activity reported into the national HMIS, so that the programme is visible to MoHP. **AC:** HMIS-conformant aggregates; reconciles with programme indicators; **attribution rule: Amakomaya supports, MoHP owns**. | **C** |
| **US-045** | As a **counsellor**, I want facility-recorded ANC visits visible in the counselling record, so that I am not asking about visits the system already knows. **AC:** facility data surfaced read-only with provenance and timestamp. | **C** |

## EPIC 6 — Analytics, M&E and evidence

| ID | Story | Pri |
|---|---|---|
| **US-050** | As a **programme manager**, I want to ask for indicator trends in natural language. **AC:** **IMPLEMENTED** (`get_analytics`, `indicator_trend`) — extend with saved queries. | **S** |
| **US-051** | As an **M&E lead**, I want counselling content classified by topic across all notes, so that I can see what is said and what is never said. **AC:** multi-label classification; **percentages never summed** (see the ODESS finding); counts primary; method documented and reproducible. | **M** |
| **US-052** | As an **M&E lead**, I want reach and outcomes disaggregated by ethnicity, age band and living arrangement, so that equity is measured not assumed. **AC:** replaces the 18 hand-maintained indicators with category disaggregation; historical continuity preserved. | **S** |
| **US-053** | As a **programme manager**, I want acquisition channel analysed, so that I know what actually brings mothers to the service. **AC:** distribution by channel and period; cross-tab with risk profile; TikTok/social tracked explicitly. | **S** |
| **US-054** | As an **M&E lead**, I want a return-contact (retention) metric, so that we can evidence relationship rather than reach. **AC:** counts mother-initiated repeat contacts; distinguishes new vs returning; trended. | **M** |
| **US-055** | As a **programme manager**, I want a reporting pack that keeps reach, engagement, behaviour, outcome and equity separate, so that no report implies impact it cannot support. **AC:** five sections never blended; every figure carries source and period; "lives potentially associated with referral" phrasing enforced — **never "lives saved"**. | **M** |
| **US-056** | As a **researcher**, I want to follow a cohort from enrolment to newborn outcome. **AC:** cohort definition by enrolment period and criteria; stage completion tracked; attrition visible. | **C** |
| **US-057** | As a **data manager**, I want a data-quality dashboard, so that the 38%-uncategorised problem is visible and shrinking. **AC:** completeness by stage/field; duplicates; orphaned enrollments; trended over time. | **S** |

## EPIC 7 — Governance and data protection

| ID | Story | Pri |
|---|---|---|
| **US-060** | As a **system**, I want to check tele-call consent before any outbound contact, so that we never call a woman who declined. **AC:** consent checked at worklist build **and** at call time; declined clients excluded; override requires a recorded reason. | **M** |
| **US-061** | As a **researcher**, I want a de-identified export, so that analysis never requires access to identifiers. **AC:** names, phone, email, GPS, free-text-embedded identifiers removed; k-anonymity threshold applied; export logged and approved. | **M** |
| **US-062** | As a **data protection officer**, I want free-text fields scanned for embedded identifiers, so that de-identification is real. **AC:** detects phone numbers, names, addresses in remarks/suggestion fields; flags before export. | **S** |
| **US-063** | As an **administrator**, I want metadata changes tracked and reviewed, so that a version-58 programme has a change history. **AC:** metadata snapshot diffing; change log; review before production apply. | **S** |
| **US-064** | As a **mother**, I want my data deleted on request, so that my rights are real. **AC:** deletion path across DHIS2 and FHIR; audit of what was deleted; legal-retention exceptions documented. | **C** |

## EPIC 8 — Platform and developer experience

| ID | Story | Pri |
|---|---|---|
| **US-070** | As a **developer**, I want counselling-domain MCP tools rather than generic DHIS2 calls, so that assistants can work at the level of the actual job. **AC:** `counselling_worklist`, `counselling_briefing`, `log_counselling_call`, `counselling_risk_summary`; each independently tested. | **M** |
| **US-071** | As a **developer**, I want a safe DHIS2 tracker write path, so that logging is possible without opening general write access. **AC:** narrow, validated, idempotent writes to `Call Details` and `Follow Up` only; dry-run mode; write scope explicit in config. | **M** |
| **US-072** | As a **developer**, I want integration tests against a disposable DHIS2 instance, so that changes are verified without touching production. **AC:** containerised DHIS2 with seeded metadata; CI-runnable; no production credentials in CI. | **S** |
| **US-073** | As an **operator**, I want structured logs and health checks, so that failures are diagnosable. **AC:** JSON logs; `/health` under HTTP transport; connector-level status in `dhis2_ping` / `fhir_ping` / `terminology_ping`. | **S** |
| **US-074** | As a **developer**, I want a shared identity-resolution library, so that TEI↔Patient mapping is not reimplemented per repo. **AC:** single module consumed by MCP, recommendation API and portal. | **C** |
| **US-075** | As a **developer**, I want the duplicated newborn data elements consolidated, so that the same fact is not captured twice. **AC:** duplication mapped; single source chosen per field; migration plan; no historical data loss. | **S** |

---

# PART 5 — SUGGESTED SEQUENCING

```
SPRINT 0 · SECURE          US-001…005  ·  nothing ships until these do
   least-privilege account · secrets out of config · rotate · HAPI
   determination · TLS enforcement

SPRINT 1 · SEE             US-010, US-011, US-006
   worklist + pre-call briefing + audit logging
   ▸ read-only. Immediate daily value, zero write risk.

SPRINT 2 · WRITE           US-071, US-012, US-013, US-014
   narrow tracker write path, then call logging
   ▸ the first real time saving for counsellors

SPRINT 3 · SAFETY          US-020…023, US-025, US-060
   risk scoring · danger-sign triage · miscarriage suppression · consent
   ▸ US-025 and US-060 are harm-prevention, not features

SPRINT 4 · MEASURE         US-051, US-054, US-055, US-057
   content classification · retention · reporting discipline · data quality
   ▸ directly closes the evidence gap in the 2026–2030 strategy

SPRINT 5 · CONNECT         US-040, US-041, US-042
   TEI ↔ Patient identity, then terminology mapping
   ▸ makes the platform one system instead of several

LATER                      diaspora (US-033) · family access (US-034) ·
                           HMIS reporting (US-044) · research (US-056, US-061)
```

---

# PART 6 — OPEN QUESTIONS

| # | Question | Blocks |
|---|---|---|
| 1 | **Where are the PRAMS / SORS / WHO Risk Score algorithms defined?** They exist as data elements; no scoring logic is in any repository surveyed. Are they computed in program rules, entered by hand, or not computed at all? | US-020, UC-11 |
| 2 | **Was real patient data ever written to `hapi.fhir.org`?** | US-004 — potential incident |
| 3 | **Is the `Counselor` org unit (L2) a real place or a workflow container?** It sits at level 2 alongside districts, which will distort any hierarchical analytics. | US-052 |
| 4 | **What is the relationship to One Heart Worldwide?** They hold read/write data access to the programme. Partner, client, or implementer? | Governance, US-060 |
| 5 | **Are the 19,699 enrollees all real counselees**, or does the figure include test and duplicate records? | Every reach figure |
| 6 | **Which counselling data elements are actually used?** 160 elements is a large form; low-completion fields should be retired rather than maintained. | US-057, US-075 |
| 7 | **Is there a clinically approved danger-sign rule set?** US-021 must not ship on rules written by engineers. | US-021, US-022 |
| 8 | **Do the diaspora mothers appear in DHIS2 at all**, or only in the WhatsApp records? The org unit hierarchy has no path for them. | US-033 |

---

## Traceability

Every use case and story above derives from one of: the MCP source tree (`src/digital_health_mcp/`), live DHIS2 metadata for programme `F9Jrba2BHsJ`, the FHIR IG source (`ig-fhir-amakomaya/input/fsh/`), `mcp.amakomaya.com`, `recommendation.amakomaya.com`, or the counselling case records held in the company knowledge base. Items that could not be traced are listed in Part 6 rather than assumed.
