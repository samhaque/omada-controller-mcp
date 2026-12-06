# CLAUDE.md

## Commands
- Tests (plain assert scripts, pytest-discovered): `uv run pytest`
- Local dev: `uv sync`, then `uv run omada-mcp`
- Docker: `./scripts/build_venv_for_docker.sh` must run before `docker build` or `docker compose up --build`. The Dockerfile has no Python install step by design (only a targeted apt upgrade for base-image CVEs), it copies `.venv-docker/lib/python3.14/site-packages` in. Skipping this step fails the build with "site-packages not found."
- Regenerate the SDK: `./scripts/regenerate.sh` (after refetching `openapi/controller-spec.json` from a live controller)

## Architecture
- `src/omada_client/` is machine-generated (openapi-python-client). Never hand-edit it, regenerate instead.
- `src/omada_mcp/server.py` exposes meta-tools (search/inspect/call read/call write/refresh/info) instead of one MCP tool per Omada operation (there are 2000+). Don't add per-endpoint tools.
- The operation catalog is built from the controller's live OpenAPI spec at startup, falling back to the bundled `openapi/controller-spec.json` only if the controller is unreachable.
- Read-only by default: `catalog.classify` decides read vs write (fails closed), `call_operation` refuses writes, `call_write_operation` is registered only with `OMADA_MCP_ALLOW_WRITES=true`. Never log argument values, only keys (bodies carry secrets).
- `server.py` reads no env at import. Config goes through `load_config()`/`build_server(cfg)`, so tests build servers from a `Config`.
- HTTP guards live in `http_run_kwargs`: FastMCP's `auto` mode skips Origin/Host checks on non-loopback connections, so an explicit empty `allowed_origins` list forces the Origin check (spec MUST). `tests/test_server.py` covers it.
- The SDK generator is pinned in `scripts/regenerate.sh` and configured by `openapi/generator-config.yml`. The generated client uses `httpx2`. `tests/test_sdk.py` imports every generated module.
- `.venv-docker` (built by `scripts/build_venv_for_docker.sh`) is always linux/amd64, even when built on macOS. Don't confuse it with the native `.venv` used for local dev.

## Environment
- Needs `OMADA_CLIENT_ID` / `OMADA_CLIENT_SECRET` (or their `_FILE` variants, or `~/.omada.env`) to run against a real controller. Without one reachable, the server falls back to the bundled spec snapshot, expected in a sandboxed environment, not a bug.
- `OMADA_MCP_AUTH_TOKEN` is required for the HTTP transport (the server refuses to start beyond loopback without it); unset is fine for stdio.
- Live checks must stay read-only. Tests and smoke scripts never call `call_write_operation` against a real controller.
- One-off probes of the write path (multipart, request shape) are allowed only when the owner asks for them, and only with a site or resource id that does not exist, so the controller rejects the call (unknown site returns error -1505). Never probe with a real id.

## Conventions
- Changelog: Keep a Changelog format in `CHANGELOG.md`, semver tags (`vX.Y.Z`).
