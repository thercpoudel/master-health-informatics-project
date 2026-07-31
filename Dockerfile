# Remote deployment image for the Digital Health MCP server (DHIS2 + FHIR
# connectors, browser custom connector).
FROM python:3.11-slim

WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -e . \
    && useradd --create-home --uid 1000 mcp \
    && chown -R mcp:mcp /app
USER mcp

# Hosting platforms set PORT; default to 8000 locally.
ENV MCP_TRANSPORT=http
ENV HOST=0.0.0.0
ENV PORT=8000
EXPOSE 8000

CMD ["digital-health-mcp"]
