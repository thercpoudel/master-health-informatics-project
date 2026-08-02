"""Nepal OCL Terminology connector.

An independent, read-only connector that exposes Nepal's public Open Concept
Lab (https://ocl.hmis.gov.np) to MCP clients as a set of terminology tools:
organizations, sources, collections, concepts, mappings, search, validation,
translation and AI-assisted semantic services.

The connector is self-contained (its own config, client, cache and tools) and
does not import from -- or depend on -- the DHIS2 or FHIR connectors.
"""
