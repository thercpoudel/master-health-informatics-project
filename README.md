# Digital Health MCP Server

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![MCP](https://img.shields.io/badge/protocol-MCP-8A2BE2.svg)](https://modelcontextprotocol.io)

Connect **any DHIS2 instance**, **any FHIR R5 server**, and **Nepal's Open
Concept Lab (OCL) terminology service** to Claude and other AI assistants
through the [Model Context Protocol](https://modelcontextprotocol.io).
Point it at a URL, give it credentials (where needed), and your AI client can
explore the org unit hierarchy, search metadata, pull analytics, read/write
clinical FHIR resources, and discover / validate / map health terminology --
all in plain language. No custom integration per instance.

DHIS2 is the world's largest health information management system, used as the
national HMIS in more than 80 countries. FHIR (Fast Healthcare Interoperability
Resources) is the HL7 standard for exchanging clinical data, implemented by
HAPI FHIR and most modern EHRs. OCL (Open Concept Lab) is an open terminology
platform; Nepal runs a public national OCL hosting SNOMED CT, ICD-11 and local
Nepali dictionaries. This server turns all three into tools your AI assistant
can actually query -- as **three independent, coexisting connectors** in one
MCP server.

---

## What it does

Ask your assistant questions like:

> *"Connect to our DHIS2 and show the ANC 1st visit coverage trend
> over the last 12 months."*
>
> *"Search the FHIR server for patients  born after 2024, then pull
> everything on file for the first match."*

and it will resolve the indicator and org unit names to UIDs (or FHIR search
parameters), run the query, and explain the result. No UIDs, no API syntax,
no manual exports.

## Features

Each connector is an independent, self-contained module. Configure either or
both -- they coexist in the same MCP server without interfering with each
other.

### DHIS2 connector

| Capability | Tools |
|---|---|
| **Connection** | `dhis2_ping`, `dhis2_whoami`, `dhis2_api_overview` |
| **Metadata search** | `search_metadata`, `list_org_units`, `org_unit_children`, `list_data_sets`, `list_programs` |
| **Aggregate data** | `get_analytics`, `get_analytics_raw`, `get_data_value_set` |
| **Tracker / events** | `get_events`, `get_enrollments` |
| **Resources** | live `system/info`, relative-period reference |
| **Prompts** | `explore_instance`, `indicator_trend` |

- Works with **any** instance via environment variables
- Supports **personal access tokens** or **basic auth**
- Resolves names to UIDs automatically, so users never touch identifiers
- Name-resolved, tabular analytics output ready for analysis
- Self-signed cert and API-version overrides for national deployments

### FHIR R5 connector

| Capability | Tools |
|---|---|
| **Connection** | `fhir_ping`, `fhir_capability_statement` |
| **Search** | `fhir_search` (any resource type, follows pagination) |
| **CRUD** | `fhir_read`, `fhir_create`, `fhir_update`, `fhir_patch`, `fhir_delete` |
| **Operations** | `fhir_validate` (`$validate`), `patient_everything` (`Patient/$everything`), `export_bundle` |
| **Resources** | live server `CapabilityStatement` summary |
| **Prompts** | `explore_fhir_server`, `patient_summary` |

- Works with **any** FHIR R5 server (HAPI FHIR, or any conformant server)
- Generic resource-type tools -- no per-resource code needed for new types
- Supports bearer tokens, basic auth, or anonymous access (many public/test
  servers require no credentials)
- Surfaces `OperationOutcome` detail on errors instead of raw HTTP bodies
- Self-signed cert overrides for local/private deployments

### Terminology connector (Nepal OCL)

Read-only, semantic-interoperability layer over Nepal's public OCL
(`https://ocl.hmis.gov.np`). **No credentials required** -- it works out of
the box against the public server.

| Capability | Tools |
|---|---|
| **System** | `terminology_ping`, `terminology_status`, `terminology_version` |
| **Organizations** | `list_organizations`, `get_organization` |
| **Sources** | `list_sources`, `search_sources`, `get_source` |
| **Collections** | `list_collections`, `search_collections`, `get_collection`, `expand_collection` |
| **Concepts** | `search_concept`, `lookup_concept`, `concept_details`, `search_by_name`, `search_by_code`, `search_by_synonym`, `search_by_language`, `list_concept_versions` |
| **Mappings** | `find_mapping`, `find_equivalent`, `find_related`, `find_parent`, `find_children` |
| **Translation** | `translate_code`, `translate_concept` |
| **Validation** | `validate_code`, `concept_exists`, `validate_mapping` |
| **Unified search** | `terminology_search` (across concepts/sources/collections/orgs/mappings) |
| **AI semantic services** | `suggest_mapping`, `suggest_standard_code`, `semantic_similarity`, `find_duplicate_concepts`, `explain_mapping`, `confidence_score` |
| **Resources** | live `terminology://sources`, `terminology://sources/{owner}/{id}` |
| **Prompts** | `explore_terminology`, `map_local_to_standard`, `translate_between_systems` |

- **Generic by design** -- lists whatever sources/collections exist on the
  server, so new terminologies added to OCL appear automatically with no code
  change
- Searches by code, preferred name, synonym or **language** -- English *or*
  Nepali (Devanagari), e.g. `उच्च रक्तचाप`, `गर्भावस्था`
- Async HTTP with connection pooling, automatic retry/backoff, transparent
  pagination and an in-memory TTL cache
- **Read-only**: discovery, validation, mapping and translation only -- no
  create/update/delete/import/publish tools exist
- Optional token auth so the same connector can target a private OCL later

## Supported terminologies

The connector surfaces everything published on Nepal OCL, including:

| Source | Type | What it is |
|---|---|---|
| `SNOMEDCT` | External | SNOMED CT clinical terminology |
| `ICD11` | External | WHO ICD-11 |
| `OPTION` | Dictionary | HMIS options / diagnoses |
| `NMD` | Dictionary | Nepal Medicines Dictionary |
| `RecDD` | Dictionary | e-Recording Data Dictionary |
| `RepMD` | Dictionary | e-Reporting Metadata Dictionary |
| `NIDD` | Indicator Registry | National Indicator Dictionary |
| `NHFR` | External | Nepal Health Facility Registry |
| `NEPAL` | Dictionary | Nepal Administrative Divisions |
| ... | | any other source added to the server |

Because the tools enumerate the live server, this list is illustrative, not
hard-coded -- run `list_sources` for the current, complete set.

## Quick start

### 1. Install

```bash
git clone 
cd 

# with uv (recommended)
uv venv && source .venv/bin/activate
uv pip install -e .

# or with pip
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

### 2. Configure

```bash
cp .env.example .env
# edit .env with your instance URL(s) and credentials
```

Try it against public demo/test servers first (no setup needed) -- set either
or both blocks:

```env
# DHIS2
DHIS2_BASE_URL=https://play.im.dhis2.org/stable-2-40-12
DHIS2_USERNAME=admin
DHIS2_PASSWORD=district

# FHIR R5
FHIR_BASE_URL=https://hapi.fhir.org/baseR5

# Terminology (Nepal OCL) -- optional; defaults to the public server, so you
# can leave this out entirely and the terminology tools just work.
# OCL_BASE_URL=https://ocl.hmis.gov.np
```

### 3. Test with MCP Inspector

```bash
mcp dev src/digital_health_mcp/server.py
```

Open the Inspector, list the tools, and run `dhis2_ping`, `fhir_ping` and/or
`terminology_ping`. You should see the instance version (or FHIR version +
software, or the OCL connection status) come back.

### 4. Connect to Claude Desktop

Add to your `claude_desktop_config.json`
(`%APPDATA%\Claude\` on Windows,
`~/Library/Application Support/Claude/` on macOS):

```json
{
  "mcpServers": {
    "digital-health": {
      "command": "digital-health-mcp",
      "env": {
        "DHIS2_BASE_URL": "https://play.im.dhis2.org/stable-2-40-12",
        "DHIS2_USERNAME": "admin",
        "DHIS2_PASSWORD": "district",
        "FHIR_BASE_URL": "https://hapi.fhir.org/baseR5"
      }
    }
  }
}
```

Restart Claude Desktop. Both the DHIS2 and FHIR tools appear in the tools
menu. Omit either provider's variables if you only want one connector active
-- the other's tools will simply return a clear configuration error if
called.

### 5. Or run with Docker (remote / HTTP transport)

```bash
docker build -t digital-health-mcp .
docker run --rm -p 8000:8000 --env-file .env digital-health-mcp
```

The image defaults to `MCP_TRANSPORT=http`, serving streamable-HTTP at
`http://localhost:8000/mcp` -- use this for a browser custom connector or any
remote MCP client. Set `MCP_TRANSPORT=stdio` to override for local use.

## Configuration reference

### DHIS2

| Variable | Required | Description |
|---|---|---|
| `DHIS2_BASE_URL` | yes | Instance URL, with or without `/api` |
| `DHIS2_PAT` | one of | Personal access token (`d2pat_...`) |
| `DHIS2_USERNAME` / `DHIS2_PASSWORD` | one of | Basic-auth credentials |
| `DHIS2_API_VERSION` | no | Pin an API version, e.g. `40` |
| `DHIS2_VERIFY_SSL` | no | `false` for self-signed certs |
| `DHIS2_TIMEOUT` | no | Request timeout in seconds (default 60) |

A personal access token is safer than a password and is recommended for shared
or hosted deployments.

### FHIR R5

| Variable | Required | Description |
|---|---|---|
| `FHIR_BASE_URL` | yes | FHIR endpoint root, e.g. `https://hapi.fhir.org/baseR5` |
| `FHIR_TOKEN` | no | Bearer token, preferred over username/password |
| `FHIR_USERNAME` / `FHIR_PASSWORD` | no | Basic-auth credentials |
| `FHIR_VERIFY_SSL` | no | `false` for self-signed certs |
| `FHIR_TIMEOUT` | no | Request timeout in seconds (default 60) |

Credentials are optional -- many public/test FHIR servers accept anonymous
access. If none are set, requests are sent unauthenticated.

### Terminology (Nepal OCL)

Every variable is optional; with none set the connector targets Nepal's public
OCL read-only.

| Variable | Required | Description |
|---|---|---|
| `OCL_BASE_URL` | no | OCL site root. Default `https://ocl.hmis.gov.np` |
| `OCL_API_PATH` | no | REST API path under the root. Default `/oclapi` |
| `OCL_TOKEN` | no | API token, only for private OCL deployments |
| `OCL_VERIFY_SSL` | no | `false` for self-signed certs |
| `OCL_REQUEST_TIMEOUT` | no | Request timeout in seconds (default 30) |
| `OCL_MAX_RETRIES` | no | Retries for transient/5xx failures (default 3) |
| `OCL_CACHE_ENABLED` | no | `false` to disable the response cache (default true) |
| `OCL_CACHE_TIMEOUT` | no | Cache entry lifetime in seconds (default 3600) |

Nepal OCL is public, so no authentication is needed for browsing. `OCL_TOKEN`
exists only so the same connector can point at a private OCL later.

## Example session

```
You:  Is the connection working?
AI:   [dhis2_ping] Connected to DHIS2 version 2.40.12.
      [fhir_ping]  Connected to HAPI FHIR Server, FHIR 5.0.0.

You:  What's the trend of BCG doses given in Bo district last 12 months?
AI:   [search_metadata] found indicator "BCG doses given"
      [list_org_units]  found org unit "Bo"
      [get_analytics]   periods=LAST_12_MONTHS
      Here is the monthly trend ... (table + summary)

You:  Find patient Ada born 1990-01-01 and summarise her record.
AI:   [fhir_search]        found Patient/913070
      [patient_everything] pulled conditions, observations, encounters
      Here's the clinical summary ...
```

## Architecture

```
Digital Health MCP (one FastMCP server)
├── DHIS2 Connector
├── FHIR Connector
└── Terminology Connector (Nepal OCL)   <-- new, independent

src/digital_health_mcp/
├── server.py           # FastMCP instance; registers all three connectors'
│                         tools, resources and prompts
├── dhis2/                # DHIS2 connector
│   ├── config.py        # env-driven settings, URL normalisation
│   ├── client.py         # httpx wrapper -- auth, paging, error handling
│   └── tools/
│       ├── system.py    # connection + instance info
│       ├── metadata.py  # name → UID discovery
│       ├── analytics.py # aggregate queries + raw data values
│       └── tracker.py   # events + enrollments
├── fhir/                  # FHIR R5 connector (same shape as dhis2/)
│   ├── config.py        # env-driven settings, URL normalisation
│   ├── client.py         # httpx wrapper -- auth, Bundle pagination,
│   │                       OperationOutcome-aware error handling
│   └── tools/
│       ├── system.py    # connection + CapabilityStatement
│       ├── search.py    # generic resource search
│       ├── crud.py      # read / create / update / patch / delete
│       └── operations.py # $validate, Patient/$everything, Bundle export
└── terminology/          # Nepal OCL terminology connector
    ├── config.py        # env-driven settings (public defaults)
    ├── client.py         # async httpx wrapper -- retry, pooling,
    │                       header-based pagination, cache integration
    ├── cache.py         # async TTL in-memory response cache
    ├── models.py        # compact normalisers for OCL objects
    ├── exceptions.py    # OCLError hierarchy
    ├── tools/
    │   ├── system.py        # ping / status / version
    │   ├── organizations.py # list / get orgs
    │   ├── sources.py       # list / search / get sources (code systems)
    │   ├── collections.py   # list / search / get / expand collections
    │   ├── concepts.py      # search / lookup / detail / versions
    │   ├── mappings.py      # equivalents / related / parent / children
    │   ├── search.py        # unified cross-resource search
    │   ├── validation.py    # validate code / concept / mapping
    │   ├── translation.py   # translate code / concept between systems
    │   └── semantic.py      # AI-assisted mapping/similarity evidence
    ├── prompts/          # explore / map / translate workflows
    └── resources/        # live terminology://sources resources
```

Each connector lives in its own top-level folder (`dhis2/`, `fhir/`,
`terminology/`) with its own config, client, and tools -- none nested inside
another. All three register into the one shared `FastMCP` instance in
`server.py`. No connector imports from another, so any one can be configured,
extended, or left unconfigured without affecting the others. The model never
needs a raw identifier: DHIS2 tools resolve names to UIDs via
`search_metadata`, FHIR tools accept human-readable search parameters, and
terminology tools resolve human terms (in English or Nepali) to codes via
`search_concept`.

The terminology connector is the platform's **semantic-interoperability
layer**: it lets an AI assistant discover, understand, validate, map and
explain health terminology in natural language, independently of DHIS2 and
FHIR.

## Security notes

- Credentials are read from the environment, never hard-coded or sent to the model.
- Prefer a personal access token (DHIS2) or bearer token (FHIR) scoped to the
  minimum authority needed.
- `.env` is git-ignored. Do not commit credentials.
- The DHIS2 connector only reads; it defines no write/delete tools.
- The FHIR connector does define write tools (`fhir_create`, `fhir_update`,
  `fhir_patch`, `fhir_delete`) because CRUD is core to working with clinical
  resources -- scope the server's credentials to a role you're comfortable
  granting write access to, and prefer a read-only token if you only need to
  query data.
- The terminology (OCL) connector is **strictly read-only** -- it defines no
  create/update/delete/import/publish/edit tools, only discovery, validation,
  mapping and translation. Tool arguments that become URL path segments (org
  ids, source codes, concept codes) are validated against a strict pattern to
  prevent SSRF, and absolute URLs targeting any other host are refused.

## Development

```bash
pip install -e ".[dev]"
pytest          # config + import tests (no live instance needed)
ruff check .
```

## Nepal OCL example queries

Ask your assistant things like:

> *"Is the terminology server up? List the available terminologies grouped by
> type."*
>
> *"Find the SNOMED CT and ICD-11 codes for hypertension, and tell me your
> confidence in each."*
>
> *"What does the local RecDD code 263495000 map to in SNOMED CT?"*
>
> *"Search the Nepali term गर्भावस्था and show the matching concepts."*
>
> *"Does code 840720007 exist in the OPTION source, and what is it?"*
>
> *"Expand the NCD register collection (HMIS5.9) and list its concepts."*

Typical tool chains:

```
terminology_ping → list_sources → search_concept("hypertension")
  → suggest_standard_code("hypertension")        # SNOMED CT + ICD-11 candidates
  → concept_details(...) → find_equivalent(...)  # confirm the mapping

search_by_language("गर्भावस्था", locale="ne")     # Nepali search
  → concept_details(...) → translate_code(..., to_source="SNOMEDCT")
```

## AI semantic services

Six tools return **structured evidence packages** the AI client reasons over
(the connector itself calls no external LLM): `suggest_mapping`,
`suggest_standard_code`, `semantic_similarity`, `find_duplicate_concepts`,
`explain_mapping`, `confidence_score`. Each response carries the matched
concept, terminology, a transparent 0–1 lexical confidence score with a band
(high/moderate/low), the relationship, an explanation and the supporting
evidence. Confidence is a retrieval signal to guide review, **not** a clinical
judgement -- confirmed mappings always come from OCL's own mapping graph.

## Limitations

- **Read-only.** The terminology connector cannot create, edit, import or
  publish terminology; use OCL's own web UI for authoring.
- **Data reflects the server.** Concept coverage, mappings, synonyms and
  locales are exactly what Nepal OCL publishes; gaps in the source data appear
  as gaps in results.
- **AI confidence is lexical, not semantic.** The similarity score is a
  name-based retrieval heuristic. Treat suggested (unmapped) matches as
  candidates for human/AI review, not as authoritative mappings.
- **Public-server rate/availability.** The connector retries transient errors
  and caches responses, but availability ultimately depends on the public
  server.
- **Cache staleness.** Cached responses live for `OCL_CACHE_TIMEOUT` seconds
  (default 1h); lower it or disable the cache if you need the very latest edits.

## Roadmap



## Contributing


## License


## Acknowledgements




## Prompt Examples:
1. Connect to the configured DHIS2 instance and verify the connection. Then identify the available maternal health indicators, retrieve the ANC first visit coverage trend for the last 12 months by district, and provide a summary of key trends and any unusual changes.

2. Connect to the configured FHIR R5 server. Search for a patient named "Ada" born after 1990, retrieve the complete patient record using Patient/$everything, and generate a concise clinical summary including demographics, conditions, medications, observations, and recent encounters.


3. Verify both the DHIS2 and FHIR connections. Use DHIS2 to identify districts with the lowest ANC coverage over the past year, then explain how FHIR patient-level data could be used to investigate the possible causes. Do not modify any data—perform a read-only analysis and provide recommendations for public health decision-making.



4. You are connected to a DHIS2 instance through the Digital Health MCP Server.

Objective:
Analyze ANC First Visit Coverage for the last 12 completed months.

Steps:
1. Verify the DHIS2 connection.
2. Find the correct ANC First Visit Coverage indicator automatically.
3. Retrieve data grouped by district using LAST_12_MONTHS.
4. Calculate:
   - National average
   - Top 10 performing districts
   - Bottom 10 performing districts
   - Highest and lowest monthly values
5. Identify unusual changes (>15% increase or decrease from the previous month).
6. Summarize the results in concise bullet points.

Output:
- Short executive summary
- Markdown table of Top 10 and Bottom 10 districts
- Key observations (maximum 6 bullets)
- Recommended follow-up actions (maximum 3 bullets)

Rules:
- Use only available DHIS2 metadata.
- Resolve names automatically.
- Do not ask follow-up questions.
- Do not explain internal tool usage.
- Keep the total response under 700 words.



5. You are connected to both DHIS2 and a FHIR R5 server.

Objective:
Identify areas with low ANC service coverage and explain possible clinical causes using available FHIR data.

Workflow:
1. Verify both connections.
2. From DHIS2:
   - Find the ANC First Visit Coverage indicator.
   - Retrieve district-level data for LAST_12_MONTHS.
   - List the 10 districts with the lowest average coverage.
3. For those districts:
   - Use available FHIR patient data (read-only).
   - Summarize common observations, conditions, encounters, and service utilization patterns.
4. Correlate population-level trends with patient-level evidence.
5. Highlight possible reasons for low coverage.

Output:
## Executive Summary

## Lowest Performing Districts
| District | Coverage | Observation |

## Clinical Findings
- Common conditions
- Missed follow-ups
- Encounter patterns
- Data completeness issues

## Recommendations
- Immediate actions
- Medium-term improvements
- Data quality improvements

Rules:
- Read-only analysis.
- Never modify data.
- Do not explain MCP internals.
- Keep the response concise (under 800 words).
- If FHIR data is unavailable for a district, state "No supporting patient data available."


6. You are connected to Nepal's Open Concept Lab (OCL) through the Digital
Health MCP Server's terminology connector.

Objective:
Standardise a set of local clinical terms to international codes.

Steps:
1. Verify the terminology connection (terminology_ping) and list the available
   terminologies (list_sources), noting which are SNOMED CT / ICD-11.
2. For each input term (English or Nepali) -- e.g. "Hypertension", "HTN",
   "उच्च रक्तचाप", "Pregnancy", "गर्भावस्था", "ANC":
   - Search OCL (search_concept / search_by_language).
   - Suggest the best SNOMED CT and ICD-11 codes (suggest_standard_code).
   - Where an explicit OCL mapping exists, confirm it (find_equivalent /
     translate_code) and mark the match as CONFIRMED; otherwise mark it
     SUGGESTED and give your confidence.

Output:
- A Markdown table: Input term | Language | Local concept | SNOMED CT | ICD-11 |
  Relationship | Confidence | Confirmed?
- A short note on any terms with no good match.

Rules:
- Read-only; never attempt to create or edit terminology.
- Prefer confirmed OCL mappings over name-based guesses.
- State confidence honestly and flag uncertain matches for human review.