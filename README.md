# omada-controller-mcp

[![CI](https://github.com/samhaque/omada-controller-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/samhaque/omada-controller-mcp/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![FastMCP](https://img.shields.io/badge/MCP-FastMCP%204-7C3AED?style=flat-square)
![Docker](https://img.shields.io/badge/docker-ready-2496ED?style=flat-square&logo=docker&logoColor=white)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg?style=flat-square)](LICENSE)

MCP server for a TP-Link Omada SDN controller, so Claude Code and other MCP-aware agents can query and manage it directly. Includes a typed Python SDK generated from the controller's own live OpenAPI spec, plus a hand-written auth shim for Omada's non-standard client-credentials flow.

## Architecture

```mermaid
flowchart LR
    Agent(["🤖 Claude Code<br/>or any MCP client"])

    subgraph MCP["📦 omada-controller-mcp"]
        direction TB
        Server["⚡ FastMCP Server<br/>8 meta-tools, +1 write tool on opt-in"]
        Catalog["📖 Operation Catalog<br/>search, schema, read/write split, dispatch"]
        Auth["🔐 OmadaSession<br/>client-credentials + cache"]
        Server --> Catalog
        Server --> Auth
    end

    Controller[("🌐 Omada SDN Controller<br/>your-controller.local:8043")]

    Agent == "MCP over HTTP/stdio<br/>+ bearer token" ==> Server
    Catalog -. "GET /v3/api-docs/00 All<br/>(live spec, startup + refresh)" .-> Controller
    Auth == "Authorization: AccessToken=...<br/>on every call" ==> Controller
```

The Omada API has 2000+ operations, and the count changes across firmware versions. Rather than one MCP tool per operation, a small fixed set of meta-tools searches, inspects, and dispatches against a catalog built from the controller's own live spec:

```mermaid
sequenceDiagram
    autonumber
    actor Agent as 🤖 MCP Agent
    participant Srv as ⚡ FastMCP Server
    participant Cat as 📖 Catalog
    participant Ctl as 🌐 Omada Controller

    note over Agent,Cat: 1 . discover
    Agent->>Srv: search_operations("reboot")
    Srv->>Cat: keyword match
    Cat-->>Srv: rebootDevice, rebootClient, etc.
    Srv-->>Agent: operation_id candidates

    note over Agent,Cat: 2 . inspect (on demand)
    Agent->>Srv: get_operation_schema("rebootDevice")
    Srv->>Cat: lookup + resolved $ref schema
    Cat-->>Srv: parameters + body schema
    Srv-->>Agent: schema

    note over Agent,Ctl: 3 . call (rebootDevice is a write, so it needs OMADA_MCP_ALLOW_WRITES=true)
    Agent->>Srv: call_write_operation("rebootDevice", path_params, body)
    Srv->>Ctl: POST /openapi/v1/{omadacId}/.../reboot
    Ctl-->>Srv: {errorCode: 0, result}
    Srv-->>Agent: result
```

Only `search_operations` / `get_operation_schema` results ever enter the agent's context, never all 2000+ schemas at once. Catalog tracks each controller's real API version automatically, no per-endpoint code to fall out of sync.

## Quickstart

Prebuilt image on Docker Hub, no clone required:

```bash
docker run -d -p 8000:8000 \
  -e OMADA_BASE_URL=https://your-controller.local:8043 \
  -e OMADA_CLIENT_ID=... \
  -e OMADA_CLIENT_SECRET=... \
  -e OMADA_MCP_AUTH_TOKEN=$(openssl rand -hex 32) \
  samhaq/omada-controller-mcp:latest
```

This runs read-only. To let the agent change the network, add `-e OMADA_MCP_ALLOW_WRITES=true` (see [Read-only by default](#read-only-by-default)). Upgrading from 0.1.x? See [Upgrading to 0.2.0](#upgrading-to-020).

Then connect from Claude Code:

```bash
claude mcp add --transport http omada http://localhost:8000/mcp \
  --header "Authorization: Bearer $OMADA_MCP_AUTH_TOKEN"
```

That's it, running. `OMADA_BASE_URL` defaults to `https://your-controller.local:8043` if unset, `OMADA_VERIFY_SSL` to `false` (self-signed LAN cert).

<details>
<summary>Prefer docker compose, or building from source?</summary>

```bash
git clone https://github.com/samhaque/omada-controller-mcp && cd omada-controller-mcp
cp .env.example .env   # fill in OMADA_CLIENT_ID / OMADA_CLIENT_SECRET / OMADA_MCP_AUTH_TOKEN
docker compose up -d   # pulls the same published image by default
```

Or run it directly with `uv`, no Docker at all:

```bash
uv sync
cp .env.example .env
export $(grep -v '^#' .env | xargs)
uv run omada-mcp
```

Transport defaults to `stdio` for the `uv run` path; set `FASTMCP_TRANSPORT=http` to match the Docker examples above. To build the image from source instead of pulling it, see `docker-compose.yml`'s comments.

</details>

## Tools

| Tool | Purpose |
|---|---|
| 🔍 `search_operations(query)` | Find operations by keywords (every word must match id, summary, path or tag). Each hit says whether it is a `read` or a `write` |
| 📋 `get_operation_schema(operation_id)` | One operation's parameters and body schema, on demand |
| 🧩 `get_schema(name)` | Expand a schema that `get_operation_schema` left folded ("not expanded" note) |
| 📖 `call_operation(operation_id, path_params, query_params, body)` | Run a **read** operation. Refuses anything classified as a write |
| ✏️ `call_write_operation(..., files)` | Run a **write** operation. Only exists when `OMADA_MCP_ALLOW_WRITES=true` |
| 🔄 `refresh_catalog()` | Re-fetch the live spec after a firmware upgrade, no restart needed |
| ℹ️ `server_info()` | Which spec is loaded: live vs. bundled, version, read/write counts, writes on or off |
| 🏢 `list_sites()` | Convenience: sites this controller manages |
| 📡 `list_devices()` | Convenience: all APs, switches, gateways across every site |

### Read-only by default

Out of the box nothing can change the network. Operations are split by `catalog.classify`: PUT/PATCH/DELETE are writes. A GET or POST counts as a read only when its id starts with a read verb (`get`, `check`, `list`, `query`, `export`, ...; for POST just `get`, `check`, `verify`, `print`, since Omada uses POST for statistics queries) or is on a short explicit list. The spec has GETs that change state (`stopPackageCapture`), so anything else is a write and an unknown operation fails closed.

Set `OMADA_MCP_ALLOW_WRITES=true` to register `call_write_operation`. It carries the MCP `destructiveHint` annotation, so clients such as Claude Code ask before each call, and the server asks too when the client supports elicitation (`OMADA_MCP_CONFIRM_WRITES=false` to turn that off), and `call_operation` carries `readOnlyHint`, so reads can be auto-approved. Annotations are hints, so the server also enforces the split itself.

For a guarantee the controller enforces, create the Omada client app with a view-only role (Platform Integration, controller 6.4+). Then even a misconfigured server cannot write.

Large results are cut off at `OMADA_MCP_MAX_RESPONSE_BYTES` (500 KB), so page big lists with `pageSize`/`page`. Exports and backups come back as a summary (content type, size, a text preview); only small binary files are returned inline as base64. Uploads (the 9 multipart operations) go through `call_write_operation` with `files`. Over HTTP, FastMCP caps a request body at 4 MiB, so device firmware files (`uploadUpgradeFile`) do not fit: upload those in the controller UI.

## Upgrading to 0.2.0

Four defaults changed. Each has a one-line fix.

| What changed | Who notices | Fix |
|---|---|---|
| Writes are off. `call_operation` runs reads only, and `call_write_operation` exists only when enabled. | Anyone who changes the network through the agent. | Set `OMADA_MCP_ALLOW_WRITES=true`. In Claude Code, put it in the server's `env` block of the MCP config (`"env": {"OMADA_MCP_ALLOW_WRITES": "true"}`), then restart the server. Docker: add `OMADA_MCP_ALLOW_WRITES=true` to `.env`. nooa-omada-agent forwards the variable from its own environment. |
| HTTP refuses to start beyond loopback without `OMADA_MCP_AUTH_TOKEN`, and rejects tokens shorter than 16 characters. | Docker and any `FASTMCP_HOST=0.0.0.0` deployment. | `openssl rand -hex 32`, set it as `OMADA_MCP_AUTH_TOKEN` in `.env`, and send it as `Authorization: Bearer <token>`. After 10 wrong tokens a minute from one address the server answers 429 (`OMADA_MCP_AUTH_FAIL_LIMIT`). |
| `server_info` no longer returns the controller URL, and adds `writes_enabled` and `operations_by_access`. | Scripts that read the URL from it. | Read `OMADA_BASE_URL` from your own config instead. |
| HTTP requests with an `Origin` header are refused with 403 on a LAN-bound server (the MCP spec requires it). Browsers send `Origin`, MCP clients do not. | Browser-based clients that reach the server by a LAN name or address. | Set `OMADA_MCP_ALLOWED_HOSTS` to the names clients use, then same-origin requests pass. Loopback pages on a loopback bind (for example a local Inspector) still work. |

To have the Host header checked as well (a Host outside the list gets 421), set `OMADA_MCP_ALLOWED_HOSTS` to the names or addresses clients use. Without it only the bearer token protects a LAN-bound server.

Details for every change are in [CHANGELOG.md](CHANGELOG.md), and the reasoning in [docs/SECURITY.md](docs/SECURITY.md).

## Layout

| Path | What's there |
|---|---|
| `src/omada_mcp/` | MCP server + operation catalog (spec loading, search, dispatch) |
| `src/omada_auth/auth.py` | `OmadaSession`: token fetch/cache, authenticated requests |
| `src/omada_client/` | Generated SDK, for direct Python use outside MCP. Don't hand-edit |
| `openapi/controller-spec.json` | Bundled spec, fallback only |
| `openapi/generator-config.yml` | SDK generator settings (renames two schemas whose names differ only by case) |
| `scripts/` | Regenerate the SDK, build the Docker deployment venv |
| `tests/` | Offline tests: server guards, catalog, auth, SDK imports. No live controller needed |
| `docs/SECURITY.md` | Trust model, zero-trust controls, credential handling |

## Security

Read-only by default, plus bearer token, rate limiting, Origin and Host header validation, and an audit log of argument names (never values) on the HTTP transport. See **[docs/SECURITY.md](docs/SECURITY.md)** for the full trust model and how to add TLS (reverse proxy or an overlay network like Tailscale). Credentials: env vars, `*_FILE` (Docker/K8s secrets), or `~/.omada.env`, never hardcoded.

## Using the SDK directly (no MCP)

```python
from omada_auth.auth import OmadaSession
from omada_client.api.ap import get_radios_config

session = OmadaSession(base_url="https://your-controller.local:8043", verify_ssl=False)
with session.client() as client:
    resp = get_radios_config.sync_detailed(
        omadac_id=session.omadac_id, site_id="...", ap_mac="...", client=client
    )
```

## Regenerating the SDK

```bash
curl -sk "https://your-controller.local:8043/v3/api-docs/00%20All" -o openapi/controller-spec.json
./scripts/regenerate.sh
```

The MCP server doesn't need this, it re-derives its catalog from the live spec every startup. Regeneration is only for the typed `omada_client` SDK. The script pins the generator version, generates into a temp directory first and swaps it in only on success, and `tests/test_sdk.py` fails if any generated module stops importing. The generated client uses `httpx2`, which is a declared dependency.

## Tests

```bash
uv run pytest
```

No controller is needed: the tests use a fake session and an in-memory server.
