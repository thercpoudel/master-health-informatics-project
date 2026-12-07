# Digital Health MCP Server — User Guide

Dec 7, 2026 · RC Poudel

## Overview

The Digital Health MCP Server lets Claude and other AI assistants query DHIS2, any FHIR R5 server and Nepal's national OCL terminology service in plain language, through the Model Context Protocol (MCP). Point it at a URL, add credentials where needed, and the assistant can explore metadata, pull analytics, read clinical records and map health codes, with no per-instance integration.

| Connector | Backend | Access | Credentials |
| --- | --- | --- | --- |
| DHIS2 | Any DHIS2 instance (national HMIS in 80+ countries) | Read-only | Personal access token or username/password |
| FHIR R5 | HAPI FHIR or any conformant R5 server | Read and write | Bearer token, basic auth, or none |
| Terminology | Nepal OCL (`https://ocl.hmis.gov.np`): SNOMED CT, ICD-11, Nepali dictionaries | Read-only | None for the public server |

The three connectors are independent. Configure one, two or all three; an unconfigured connector's tools return a clear configuration error and do not affect the others.

A **governance layer** sits between the AI client and every tool. It checks who the acting user is, whether their role may call that tool, which org units and patients they may see, whether consent allows it, and whether a human must approve. Every call, allowed or denied, is written to a tamper-evident audit log.

## Installation

You need Python 3.10 or later. Install with `uv` (recommended) or `pip`, or run the Docker image for an HTTP endpoint.

**With uv or pip**

```bash
git clone <repository-url>
cd mcp.digital-health-thesis-project-mhi

# uv (recommended)
uv venv && source .venv/bin/activate
uv pip install -e .

# or pip
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

This installs two commands:

| Command | What it does |
| --- | --- |
| `digital-health-mcp` | Starts the MCP server |
| `digital-health-mcp-governance` | Governance admin CLI: tool inventory, approvals, audit checks, access reports |

**With Docker**

```bash
docker build -t digital-health-mcp .
docker run --rm -p 8000:8000 --env-file .env digital-health-mcp
```

The image serves streamable HTTP at `http://localhost:8000/mcp` by default. Set `MCP_TRANSPORT=stdio` to override.

**Check it works.** Run `mcp dev src/digital_health_mcp/server.py`, open the MCP Inspector, and call `dhis2_ping`, `fhir_ping` or `terminology_status`. Each returns the backend's version or connection status.

## Configuration

All settings are environment variables. Copy `.env.example` to `.env` and fill in only the connectors you use; leaving a connector unset disables it without affecting the others.

**Quick start against public test servers** (no setup needed):

```bash
DHIS2_BASE_URL=https://play.im.dhis2.org/dev
DHIS2_USERNAME=admin
DHIS2_PASSWORD=district
FHIR_BASE_URL=https://hapi.fhir.org/baseR5
# Terminology needs nothing: it defaults to https://ocl.hmis.gov.np
```

### DHIS2

| Variable | Required | Description |
| --- | --- | --- |
| `DHIS2_BASE_URL` | Yes | Instance URL, with or without `/api` |
| `DHIS2_PAT` | One of | Personal access token (`d2pat_...`), recommended |
| `DHIS2_USERNAME` / `DHIS2_PASSWORD` | One of | Basic-auth credentials |
| `DHIS2_API_VERSION` | No | Pin an API version, e.g. `40` |
| `DHIS2_VERIFY_SSL` | No | `false` for self-signed certificates |
| `DHIS2_TIMEOUT` | No | Request timeout in seconds (default 60) |

### FHIR R5

| Variable | Required | Description |
| --- | --- | --- |
| `FHIR_BASE_URL` | Yes | FHIR endpoint root |
| `FHIR_TOKEN` | No | Bearer token, preferred over username/password |
| `FHIR_USERNAME` / `FHIR_PASSWORD` | No | Basic-auth credentials |
| `FHIR_VERIFY_SSL` | No | `false` for self-signed certificates |
| `FHIR_TIMEOUT` | No | Request timeout in seconds (default 60) |

### Terminology (Nepal OCL)

| Variable | Default | Description |
| --- | --- | --- |
| `OCL_BASE_URL` | `https://ocl.hmis.gov.np` | OCL site root |
| `OCL_API_PATH` | `/oclapi` | REST API path under the root |
| `OCL_TOKEN` | none | Only for a private OCL |
| `OCL_REQUEST_TIMEOUT` | 30 | Seconds |
| `OCL_MAX_RETRIES` | 3 | Retries on transient or 5xx errors |
| `OCL_CACHE_ENABLED` / `OCL_CACHE_TIMEOUT` | `true` / 3600 | In-memory response cache and its lifetime in seconds |
| `INTEROP_CODE_SYSTEMS` | none | JSON map of FHIR code-system URI to OCL source, e.g. `{"http://snomed.info/sct":"IHIMS/SNOMEDCT"}` |

### Governance

Governance is **off by default**; the server then behaves as if the layer did not exist. Turn it on for any deployment with real users or real data.

| Variable | Required when governed | Description |
| --- | --- | --- |
| `GOVERNANCE_ENABLED` | Yes | `true` switches the layer on |
| `OIDC_ISSUER_URL` | Yes | Keycloak realm URL that issues user tokens |
| `OIDC_AUDIENCE` / `OIDC_CLIENT_ID` | Yes | Expected token audience; client whose roles count |
| `OIDC_JWKS_URL` or `OIDC_JWKS_FILE` | No | Signing keys; defaults to the issuer's certs endpoint |
| `GOVERNANCE_LOCAL_TOKEN` | stdio only | The acting user's access token |
| `MCP_RESOURCE_SERVER_URL` | HTTP only | Public URL of this server's `/mcp` endpoint |
| `GOVERNANCE_AUDIT_HMAC_KEY` | Yes | Secret for keyed hashing of identifiers in the audit log |
| `GOVERNANCE_POLICY_FILE` | No | Custom policy; defaults to the bundled `default_policy.json` |
| `GOVERNANCE_AUDIT_LOG` | No | Audit file, e.g. `audit/audit.jsonl` |
| `GOVERNANCE_APPROVALS_DIR` / `GOVERNANCE_APPROVAL_HMAC_KEY` | No | Where approval records live and the key that signs them |
| `GOVERNANCE_READ_ONLY` | No | `true` disables every write tool |
| `GOVERNANCE_ALLOW_INSECURE_BACKENDS` | No | `true` permits `http://` backends; sandbox only |

Never commit `.env`. Prefer a token scoped to the least authority the deployment needs over an admin password.

## Connecting an AI client

Use **stdio** for one person on their own machine (Claude Desktop, Claude Code). Use **HTTP** for a shared server that several people reach over the network; only HTTP gives each caller their own identity under governance.

| Transport | Best for | Identity under governance |
| --- | --- | --- |
| stdio (default for `digital-health-mcp`) | Claude Desktop, Claude Code, local testing | One fixed user, from `GOVERNANCE_LOCAL_TOKEN` |
| HTTP (`MCP_TRANSPORT=http`, default in Docker) | Shared or remote deployments, browser custom connectors | Each request's own Keycloak bearer token |

### Claude Desktop

Edit `claude_desktop_config.json` (`~/Library/Application Support/Claude/` on macOS, `%APPDATA%\Claude\` on Windows), then restart Claude Desktop:

```json
{
  "mcpServers": {
    "digital-health": {
      "command": "digital-health-mcp",
      "env": {
        "DHIS2_BASE_URL": "https://play.im.dhis2.org/dev",
        "DHIS2_USERNAME": "admin",
        "DHIS2_PASSWORD": "district",
        "FHIR_BASE_URL": "https://hapi.fhir.org/baseR5"
      }
    }
  }
}
```

### Claude Code

```bash
claude mcp add digital-health -- digital-health-mcp
```

The server reads its settings from the environment or from `.env` in the working directory.

### Remote (HTTP)

Run the Docker image and point the client at `http://<host>:8000/mcp`. Put it behind TLS for anything beyond local testing.

## Tools reference

The server registers 39 tools. Each has a risk tier, which decides who may call it once governance is on: higher tiers touch more sensitive data.

| Tier | Meaning | Example |
| --- | --- | --- |
| probe | Connection checks and governance self-service | `dhis2_ping`, `governance_whoami` |
| T0 | Public terminology, no patient data | `terminology_search` |
| T1 | Aggregate data and metadata | `get_analytics` |
| T2 | Individual patient records | `fhir_read`, `patient_everything` |
| T3 | Writes to clinical records; always need human approval | `fhir_create` |

### DHIS2 (read-only)

| Tool | Tier | What it does |
| --- | --- | --- |
| `dhis2_ping`, `dhis2_whoami` | probe | Check the connection and the service account |
| `dhis2_api_overview` | T1 | Instance version and capabilities |
| `search_metadata` | T1 | Find indicators, data elements and other metadata by name |
| `list_org_units`, `org_unit_children` | T1 | Browse the org-unit hierarchy |
| `list_data_sets`, `list_programs` | T1 | List data sets and tracker programs |
| `get_analytics`, `get_analytics_raw` | T1 | Aggregate analytics by indicator, org unit and period |
| `get_data_value_set` | T1 | Raw data values for a data set |
| `get_events`, `get_enrollments` | T2 | Tracker events and enrollments (individual-level) |

### FHIR R5

| Tool | Tier | What it does |
| --- | --- | --- |
| `fhir_ping` | probe | Check the connection |
| `fhir_capability_statement` | T1 | Server capabilities summary |
| `fhir_search` | T2 | Search any resource type, following pagination |
| `fhir_read` | T2 | Read one resource by type and id |
| `patient_everything` | T2 | `Patient/$everything`: the full record for one patient |
| `export_bundle` | T2 | Export search results as a Bundle |
| `fhir_validate` | T2 | Run `$validate` on a resource |
| `fhir_create`, `fhir_update`, `fhir_patch` | T3 | Write clinical resources (approval required) |
| `fhir_delete` | T3 | Disabled in the default policy |

### Terminology (Nepal OCL, read-only)

These cover SNOMED CT, ICD-11 and Nepal's own dictionaries (HMIS options, Nepal Medicines Dictionary, National Indicator Dictionary, health facility registry and more). Search works in English and Nepali.

| Tool | Tier | What it does |
| --- | --- | --- |
| `terminology_status` | probe | Configured servers and code systems; optional reachability check |
| `terminology_search` | T0 | Find concepts by name, synonym, acronym or code, in any language |
| `terminology_lookup` | T0 | One concept by exact code: names, synonyms, mappings |
| `terminology_validate` | T0 | Check a code exists, is active, and matches a display |
| `terminology_browse` | T0 | Browse organizations, sources and collections |
| `terminology_suggest` | T0 | Suggest standard codes for a free-text term |
| `terminology_translate` | T0 | Translate a code into another system, e.g. SNOMED CT to ICD-11 |
| `terminology_relations` | T0 | Parents, children and related concepts |
| `terminology_compare` | T0 | Evidence on whether two concepts mean the same thing |

### Interoperability

| Tool | Tier | What it does |
| --- | --- | --- |
| `dhis2_analytics_to_fhir` | T1 | DHIS2 aggregate data as FHIR R5 `MeasureReport` resources |
| `fhir_check_codings` | T0 | Validate every coding in a FHIR resource against OCL; returns an `OperationOutcome` |

### Governance self-service

| Tool | Tier | What it does |
| --- | --- | --- |
| `governance_whoami` | probe | Your roles, tiers, scope, purpose and session state |
| `governance_declare_purpose` | probe | Set the task purpose, which controls what fields are returned |
| `governance_declare_break_glass` | probe | Record an emergency justification (needs approval to take effect) |
| `governance_approval_status` | probe | Check whether a suspended operation was approved |

## Governance

With governance on, every tool call carries a real person's identity and passes a fixed chain of checks; anything the policy does not allow is denied, and every decision is audited. The chain fails closed: if a check cannot complete, the call is refused or the result withheld.

```mermaid
flowchart LR
    C[AI client<br/>Claude or another MCP client] --> I[Identity<br/>signed Keycloak token]
    I --> P[Policy decision<br/>tier, scope, consent]
    P --> A[Approval gate<br/>human assent for T3]
    A -- approved or not required --> K[Connector<br/>DHIS2, FHIR or OCL]
    K --> R[Response gate<br/>minimise, re-check]
    R -- minimised result --> C
    R -.-> L[(Audit log: every call,<br/>allowed or denied, hash-chained)]
    K -.-> L
```

The policy decision is the core check: it compares the user's role, org-unit and patient scope, and the patient's consent against the tool's tier.

### Roles

Roles come from Keycloak (realm or client roles) and map to tiers in the policy file.

| Role | Tiers | Scope | Allowed purposes |
| --- | --- | --- | --- |
| `mcp-user` | probe, T0 | Public terminology only | — |
| `data-manager` | probe, T0, T1 | Assigned org units | reporting |
| `clinician` | probe, T0–T3 | Assigned org units and patients | clinical-care, care-coordination, reporting |
| `health-admin` | probe, T0–T3 | Any org unit, any patient | clinical-care, care-coordination, reporting |
| `approver` | probe | Approves suspended operations; holds no data access | — |

### Purpose and data minimisation

Call `governance_declare_purpose` at the start of a task. The purpose decides which fields are stripped from FHIR responses:

| Purpose | Removed from responses |
| --- | --- |
| `clinical-care` | Nothing |
| `care-coordination` (default) | Patient identifier, telecom, address, photo, contact; narrative text |
| `reporting` | All of the above plus name and birth date; notes |

### Consent

For T2 and T3 calls, the layer fetches the patient's active FHIR `Consent` on every call, with no cache, so a withdrawal applies immediately. The default mode is opt-out: only an explicit refusal denies. A refusing patient named in a request is denied up front; one reached by a broader search is filtered out of the result.

In an emergency, a clinician calls `governance_declare_break_glass` with a justification of at least 20 characters. This grants nothing on its own: the refused operation becomes an approval request that an approver must accept.

### Approvals

T3 writes, bulk reads (over 50 T2 records), break-glass overrides and privilege changes after a session has read backend content are suspended until a human decides. Approvals expire after 15 minutes, and nobody may approve their own request. Approvers use the admin CLI:

```bash
digital-health-mcp-governance pending                 # list waiting approvals
digital-health-mcp-governance show <id>               # the exact operation
digital-health-mcp-governance approve <id> --approver <name> --approver-token <JWT>
digital-health-mcp-governance deny <id> --approver <name> --approver-token <JWT>
```

The agent then calls `governance_approval_status` and retries.

### Audit

Every call (permitted, denied, suspended or failed) is appended to a hash-chained JSON Lines log, with patient identifiers HMAC-hashed.

| Command | What it does |
| --- | --- |
| `digital-health-mcp-governance verify-audit` | Checks the hash chain and reports the first broken line |
| `digital-health-mcp-governance access-report --patient <id>` | Every call that named or returned that patient, including denied attempts |
| `digital-health-mcp-governance export-audit-fhir` | Exports the log as a FHIR R5 `AuditEvent` Bundle |
| `digital-health-mcp-governance inventory` | Confirms every registered tool has a tier in the policy |

### Custom policy

Copy `src/digital_health_mcp/governance/default_policy.json`, edit tiers, roles, volume caps or purposes, and point `GOVERNANCE_POLICY_FILE` at it. A tool missing from every tier is denied. Each audit record carries the policy's version and SHA-256, so you can tell which rules applied.

## Example prompts

Ask in plain language; the assistant resolves names to IDs and picks the tools. Start any session with "Is the connection working?" to confirm which connectors are live.

| Task | Prompt | Tools the assistant typically chains |
| --- | --- | --- |
| Programme trend | "Show the ANC 1st visit coverage trend for the last 12 months." | `search_metadata` → `list_org_units` → `get_analytics` |
| Explore an instance | "What programs and data sets does this DHIS2 have?" | `list_programs`, `list_data_sets` |
| Patient summary | "Find patient Ada born 1990-01-01 and summarise her record." | `fhir_search` → `patient_everything` |
| Find a code | "Find the SNOMED CT and ICD-11 codes for hypertension." | `terminology_search`, `terminology_translate` |
| Nepali search | "Search the Nepali term गर्भावस्था and show the matching concepts." | `terminology_search` |
| Check a code | "Does code 840720007 exist in the OPTION source, and what is it?" | `terminology_validate`, `terminology_lookup` |
| Map local to standard | "What standard codes fit the local term 'pregnancy induced hypertension'?" | `terminology_suggest` → `terminology_compare` |
| Validate a resource | "Check every coding in this Condition resource against OCL." | `fhir_check_codings` |
| DHIS2 to FHIR | "Give me last quarter's BCG doses for Kathmandu as FHIR MeasureReports." | `dhis2_analytics_to_fhir` |

**Under governance**, begin a clinical task by stating its purpose, for example "I'm preparing a referral; declare purpose care-coordination." Ask "What can I access?" to have the assistant call `governance_whoami`. If a write is suspended, the assistant reports an approval ID; once an approver accepts it, ask the assistant to check the status and retry.

Code suggestions from `terminology_suggest` and `terminology_compare` are evidence for a human reviewer, not final mappings.

## Troubleshooting and limitations

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| A tool returns a configuration error | That connector's variables are not set | Set `DHIS2_BASE_URL` or `FHIR_BASE_URL` and restart the client |
| Tools don't appear in Claude Desktop | Config not reloaded, or `digital-health-mcp` not on the client's PATH | Restart Claude Desktop; use the full path to the command in `"command"` |
| SSL or certificate errors | Self-signed certificate on a national or local deployment | Set `*_VERIFY_SSL=false` (test environments only) |
| Server refuses to start with governance on | An `http://` backend, or `GOVERNANCE_AUDIT_HMAC_KEY` missing | Use HTTPS backends; set the HMAC key |
| `identity-required` / HTTP 401 | No token, or an expired or wrong-audience token | Get a fresh Keycloak token; check `OIDC_AUDIENCE` |
| `default-deny-unclassified` | The tool has no tier in the policy | Add it to a tier, then run `inventory` |
| `consent-denied` | The patient's FHIR Consent refuses this purpose or action | Respect it, or use break-glass with approval in an emergency |
| Fields missing from FHIR results | Purpose-based minimisation | Declare a purpose that permits them, if your role allows |
| Call suspended with an approval ID | T3 write, bulk read, or break-glass | An approver runs `approve <id>`; then retry |
| `verify-audit` reports a broken line | The audit file was edited or truncated | Investigate; the chain cannot be repaired in place |

### Known limitations

- **DHIS2 tracker data** (`get_events`, `get_enrollments`) is scoped by org unit only, with no patient-level scope, consent check or field minimisation.
- **Backends still see a service account**; the layer enforces the rules in front of them rather than passing the user's identity through.
- **Purpose is declared by the agent**, not independently verified.
- **Minimisation removes top-level fields only**; nested identifiers pass through.
- **Volume caps apply per call**, with no per-session budget or small-cell suppression on aggregates.
- **The audit log is tamper-evident, not tamper-proof**: someone with write access to the file can rebuild the chain.
- **Single process**: session state is in memory and approvals and audit are local files, so the server does not scale horizontally as built.
- **DHIS2 on the Bikram Sambat calendar**: `dhis2_analytics_to_fhir` does not convert those periods and flags the affected rows.
