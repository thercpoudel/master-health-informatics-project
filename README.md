# Digital Health MCP Server

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![MCP](https://img.shields.io/badge/protocol-MCP-8A2BE2.svg)](https://modelcontextprotocol.io)

Connect **any DHIS2 instance** and/or **any FHIR R5 server** to Claude and
other AI assistants through the [Model Context Protocol](https://modelcontextprotocol.io).
Point it at a URL, give it credentials, and your AI client can explore the org
unit hierarchy, search metadata, pull analytics, and read/write clinical FHIR
resources in plain language. No custom integration per instance.

DHIS2 is the world's largest health information management system, used as the
national HMIS in more than 80 countries. FHIR (Fast Healthcare Interoperability
Resources) is the HL7 standard for exchanging clinical data, implemented by
HAPI FHIR and most modern EHRs. This server turns both into tools your AI
assistant can actually query -- as two independent, coexisting connectors in
one MCP server.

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
```

### 3. Test with MCP Inspector

```bash
mcp dev src/digital_health_mcp/server.py
```

Open the Inspector, list the tools, and run `dhis2_ping` and/or `fhir_ping`.
You should see the instance version (or FHIR version + software) come back.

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
src/digital_health_mcp/
├── server.py           # FastMCP instance; registers both connectors'
│                         tools, resources and prompts
├── dhis2/                # DHIS2 connector
│   ├── config.py        # env-driven settings, URL normalisation
│   ├── client.py         # httpx wrapper -- auth, paging, error handling
│   └── tools/
│       ├── system.py    # connection + instance info
│       ├── metadata.py  # name → UID discovery
│       ├── analytics.py # aggregate queries + raw data values
│       └── tracker.py   # events + enrollments
└── fhir/                  # FHIR R5 connector (same shape as dhis2/)
    ├── config.py        # env-driven settings, URL normalisation
    ├── client.py         # httpx wrapper -- auth, Bundle pagination,
    │                       OperationOutcome-aware error handling
    └── tools/
        ├── system.py    # connection + CapabilityStatement
        ├── search.py    # generic resource search
        ├── crud.py      # read / create / update / patch / delete
        └── operations.py # $validate, Patient/$everything, Bundle export
```

Each connector lives in its own top-level folder (`dhis2/`, `fhir/`) with its
own config, client, and tools -- neither is nested inside the other. Both
register into the one shared `FastMCP` instance in `server.py`. Neither
connector imports from the other, so either can be configured, extended, or
left unconfigured without affecting the other. The model never needs a raw
identifier: DHIS2 tools resolve names to UIDs via `search_metadata`, and FHIR
tools accept human-readable search parameters directly.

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

## Development

```bash
pip install -e ".[dev]"
pytest          # config + import tests (no live instance needed)
ruff check .
```

## Roadmap



## Contributing


## License


## Acknowledgements




## Prompt Examples:
1. Connect to the configured DHIS2 instance and verify the connection. Then identify the available maternal health indicators, retrieve the ANC first visit coverage trend for the last 12 months by district, and provide a summary of key trends and any unusual changes.

2. Connect to the configured FHIR R5 server. Search for a patient named "Ada" born after 1990, retrieve the complete patient record using Patient/$everything, and generate a concise clinical summary including demographics, conditions, medications, observations, and recent encounters.


3. Verify both the DHIS2 and FHIR connections. Use DHIS2 to identify districts with the lowest ANC coverage over the past year, then explain how FHIR patient-level data could be used to investigate the possible causes. Do not modify any data—perform a read-only analysis and provide recommendations for public health decision-making.