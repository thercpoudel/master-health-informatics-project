# Changelog

All notable changes to this project are documented here.

## [Unreleased]

### Security
- Hardened all tool arguments that get interpolated into request paths
  (`resource_type`, `resource_id`, `patient_id` for FHIR; `org_unit_id` for
  DHIS2) against path traversal and SSRF: a crafted value such as
  `https://evil.example` could previously make the underlying `httpx` client
  treat it as an absolute URL and send the request to an arbitrary host
  instead of the configured server. These are now validated against a strict
  allow-list pattern before being used.

### Changed
- Renamed the `DHIS2_MCP_TRANSPORT` env var to `MCP_TRANSPORT` -- it selects
  the transport for the whole unified server, not just the DHIS2 connector.
- Dockerfile now runs as a non-root user and ships a `.dockerignore` so
  `.git`, `.venv`, `tests/`, and a local `.env` are never copied into the
  image.
- `DHIS2_TIMEOUT` / `FHIR_TIMEOUT` now raise a clear `ConfigError` on
  malformed values instead of a raw `ValueError`.
- Removed the unused `pydantic` direct dependency (nothing in this codebase
  imports it; `mcp` still pulls it in transitively).

### Added
- Nepal OCL (Open Concept Lab) **terminology connector**, coexisting with the
  DHIS2 and FHIR connectors as a third independent provider module
  (`src/digital_health_mcp/terminology/`) with its own async client, cache,
  models, exceptions, tools, prompts and resources. Read-only; targets Nepal's
  public OCL (`https://ocl.hmis.gov.np`) with zero configuration, and supports
  an optional token for private OCL deployments.
  - System: `terminology_ping`, `terminology_status`, `terminology_version`
  - Organizations: `list_organizations`, `get_organization`
  - Sources: `list_sources`, `search_sources`, `get_source`
  - Collections: `list_collections`, `search_collections`, `get_collection`,
    `expand_collection`
  - Concepts: `search_concept`, `lookup_concept`, `concept_details`,
    `search_by_name`, `search_by_code`, `search_by_synonym`,
    `search_by_language` (English/Nepali), `list_concept_versions`
  - Mappings: `find_mapping`, `find_equivalent`, `find_related`, `find_parent`,
    `find_children`
  - Translation: `translate_code`, `translate_concept`
  - Validation: `validate_code`, `concept_exists`, `validate_mapping`
  - Unified `terminology_search` across resource types
  - AI semantic services: `suggest_mapping`, `suggest_standard_code`,
    `semantic_similarity`, `find_duplicate_concepts`, `explain_mapping`,
    `confidence_score`
  - Live `terminology://sources` resources and `explore_terminology` /
    `map_local_to_standard` / `translate_between_systems` prompts
  - Async HTTP with connection pooling, retry/backoff, header-based pagination
    and an in-memory TTL cache; path-segment validation and off-host guard
    against SSRF
  - Terminology connector test suite (`tests/test_terminology_*.py`)
- CI workflow (`.github/workflows/ci.yml`) running `ruff check` and `pytest`
  on push/PR.
- HAPI FHIR R5 connector, coexisting with the DHIS2 connector as an
  independent provider module (`src/digital_health_mcp/fhir/`) with its own config,
  client, and tools, following the same structure and conventions as DHIS2
  - Connection: `fhir_ping`, `fhir_capability_statement`
  - Search: `fhir_search` (generic, any resource type, Bundle-link
    pagination)
  - CRUD: `fhir_read`, `fhir_create`, `fhir_update`, `fhir_patch`,
    `fhir_delete`
  - Operations: `fhir_validate` (`$validate`), `patient_everything`
    (`Patient/$everything`), `export_bundle`
  - Live `CapabilityStatement` resource and `explore_fhir_server` /
    `patient_summary` prompts
  - Supports bearer token, basic auth, or anonymous access
- `.env.example` covering both connectors (previously referenced by the
  README but missing from the repo)
- `.gitignore` (previously missing, so `.env` was not actually protected
  from being committed)
- FHIR connector test suite (`tests/test_fhir_config.py`)

### Changed
- Server identity renamed from `dhis2` to `digital-health` to reflect the
  multi-provider architecture (cosmetic only; does not affect the
  `mcpServers` config key clients use)
- Package renamed from `dhis2_mcp` to `digital_health_mcp`, and DHIS2 code
  moved into its own `dhis2/` subpackage so it sits side by side with
  `fhir/` instead of FHIR being nested inside a DHIS2-named folder. The
  console script is now `digital-health-mcp` (was `dhis2-mcp`); the
  distribution name is now `digital-health-mcp-server` (was
  `dhis2-mcp-server`). Anyone with an existing venv or Claude
  Desktop/Code registration needs to reinstall (`pip install -e .`) and
  re-point their `mcpServers` command at the new binary.
- README quick-start DHIS2 demo URL corrected to
  `play.im.dhis2.org/stable-2-40-12` (the previously documented
  `stable-2-41-3` instance no longer resolves)
- Pinned `mcp` to `>=1.2.0,<2.0` -- `mcp` 2.0.0 renamed
  `mcp.server.fastmcp.FastMCP`, which broke imports on a fresh install

## [0.1.0] - Initial release

### Added
- Environment-driven configuration that works with any DHIS2 instance
- Authentication via personal access token or basic auth
- HTTP client with transparent paging and friendly error messages
- Connection tools: `dhis2_ping`, `dhis2_whoami`, `dhis2_api_overview`
- Metadata discovery: `search_metadata`, `list_org_units`,
  `org_unit_children`, `list_data_sets`, `list_programs`
- Analytics: `get_analytics`, `get_analytics_raw`, `get_data_value_set`
- Tracker: `get_events`, `get_enrollments`
- Live `system/info` and relative-period resources
- `explore_instance` and `indicator_trend` prompts
- Config and import test suite
