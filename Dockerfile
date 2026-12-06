# syntax=docker/dockerfile:1
# No Python installs here, run scripts/build_venv_for_docker.sh first.
# python:3.14.10-slim, pinned by digest so a moved tag cannot change the image.
FROM --platform=linux/amd64 python:3.14.10-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604

# Debian shipped fixes for these (Trivy HIGH, 2026-12-05) after the base image
# was built. Drop this line once a rebuilt python:3.14-slim digest has them.
RUN apt-get update \
    && apt-get install -y --no-install-recommends --only-upgrade \
        libssl3t64 openssl openssl-provider-legacy libzstd1 \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd --system omada && useradd --system --gid omada --home /app omada
RUN rm -rf /usr/local/lib/python3.14/site-packages/pip*
WORKDIR /app

COPY --chown=omada:omada .venv-docker/lib/python3.14/site-packages /app/site-packages
COPY --chown=omada:omada openapi/controller-spec.json openapi/controller-spec.json

ENV PYTHONPATH=/app/site-packages \
    FASTMCP_TRANSPORT=http \
    FASTMCP_HOST=0.0.0.0 \
    FASTMCP_PORT=8000 \
    OMADA_MCP_SPEC_PATH=/app/openapi/controller-spec.json

USER omada
EXPOSE 8000

# TCP connect only: /mcp needs the bearer token, so an HTTP probe would 401.
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD ["python", "-c", "import socket; socket.create_connection(('127.0.0.1', 8000), 3).close()"]

# OMADA_BASE_URL, OMADA_CLIENT_ID, OMADA_CLIENT_SECRET set at runtime.
CMD ["python", "-m", "omada_mcp"]
