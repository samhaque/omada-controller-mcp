# Security and trust model

## Who can drive the Omada API through this server

This server reads and writes with its own client-credentials session, so whoever can reach it acts as that Omada app. It doesn't ask the MCP client to re-authenticate per call.

- **stdio** (local `uv run omada-mcp`): whoever can run this process.
- **HTTP** (the Docker/`docker compose` deployment): the container binds `0.0.0.0:8000`, so other machines on the LAN can reach it. That's the point, agents running elsewhere on your network can use it.

### Writes are off by default

Operations are classified read or write in `catalog.classify` (PUT, PATCH and DELETE are writes; a GET or POST is a read only if its id starts with a read verb such as `get`, `list`, `query` or `check`, or is on a short explicit list; everything else is a write, including the few GETs that change state, like `stopPackageCapture`). With `OMADA_MCP_ALLOW_WRITES` unset:

- `call_operation` (annotated `readOnlyHint`) refuses every write operation, checked in the server, not just hinted.
- `call_write_operation` is not registered at all.

With `OMADA_MCP_ALLOW_WRITES=true`, `call_write_operation` is registered with `destructiveHint`, which makes MCP clients ask the user before each call. That prompt is the client's behavior, not the server's, so treat it as a convenience. The server also asks the user itself (MCP elicitation) when the client supports it: declining or cancelling sends nothing. This is best effort. A client without elicitation, or one on the 2026-07-28 protocol era (which has no server-to-client requests), is not blocked, and the audit log records `confirmation: unsupported` for those calls. `OMADA_MCP_CONFIRM_WRITES=false` turns the question off. The server still refuses read operations on the write tool and write operations on the read tool.

The strongest control is on the controller: create the client app under Platform Integration with a view-only role (controller 6.4+). The controller then rejects writes no matter what this server does.

### The HTTP port

Over HTTP, `OMADA_MCP_AUTH_TOKEN` is required. The server refuses to start without it unless it listens on loopback only, and it rejects tokens shorter than 16 characters. `docker-compose.yml` also refuses to start without it. It is a single shared-secret bearer token, not OAuth: enough to stop opportunistic LAN access, not a substitute for network segmentation if your LAN itself isn't trusted.

### Why a static token and not OAuth

The MCP authorization spec makes authorization OPTIONAL. For HTTP it says implementations SHOULD follow its OAuth model, and for stdio they SHOULD NOT and should read credentials from the environment instead. This server follows that for stdio. For HTTP it deviates on purpose: it is a single-tenant tool run by one person against their own controller, so there is no second user, no third-party client to register and no authorization server to point at. A static bearer token is the smaller attack surface. The spec's token rules that still apply are met:

- The token is read only from the `Authorization` header, never from the query string.
- It is compared in constant time, on bytes. A missing or wrong token gets 401.
- The token a client sends is never forwarded to the controller (no token passthrough). The server uses its own controller session.
- FastMCP's own docs mark its static verifier as development only, so this server ships its own check rather than using it.

Use a reverse proxy with real authentication in front, or an overlay network, if you need more than one identity.

## Controls on the HTTP transport

- **Bearer token**, above. Constant-time comparison on bytes.
- **Failed-login limiter**: after `OMADA_MCP_AUTH_FAIL_LIMIT` (default 10) 401s from one client IP within a minute, that IP gets 429 for the rest of the window. It runs ahead of authentication and keys on the client address uvicorn reports. uvicorn trusts `X-Forwarded-For` only from 127.0.0.1 (its `FORWARDED_ALLOW_IPS` default), so a remote client cannot forge it, and a proxy on the same host (outside Docker) gives the real client addresses. In every other setup all clients share one counter, so one bad actor would block everyone: a proxy on another address or in another container, and Docker Desktop on Mac or Windows, where published-port traffic arrives from a single gateway address. There, raise the limit or set 0 and limit at the proxy. State is in memory, per process.
- **Rate limiting** (`RateLimitingMiddleware`), a flood guard on tool calls (default 20 req/s, `OMADA_MCP_RATE_LIMIT`). It runs after authentication and uses one shared bucket, so it does not slow down token guessing, the limiter above does that.
- **Origin and Host validation** (DNS rebinding). The MCP spec says a server MUST answer an invalid `Origin` with 403. On a LAN-bound server without `OMADA_MCP_ALLOWED_HOSTS`, every request that carries an `Origin` header gets 403. With the allowlist set, an Origin that matches the request's own origin passes and any other gets 403. On a loopback bind, a loopback page (a local Inspector) passes. MCP clients send no `Origin`, so they are unaffected. FastMCP's `"auto"` mode alone skips these checks for connections that arrive on a non-loopback address (checked against FastMCP 4.2.7), which is why the server passes an explicit empty origin list. The Host header is checked only when you set `OMADA_MCP_ALLOWED_HOSTS` (comma-separated hostnames): a Host outside the list gets 421. Without it, a LAN client can reach the server by any name, and the bearer token is what protects it.
- **Audit log**, one JSON line per tool call on the `omada_mcp.audit` logger (stderr): tool, `operation_id`, path params, and the *names* of query and body fields, plus outcome and duration. Values are never logged, since bodies carry Wi-Fi PSKs, RADIUS secrets and admin passwords, and uploads carry certificates.
- **Errors**: only messages this server has already scrubbed of tokens reach the client; anything unexpected becomes a generic error.
- **Path parameters** are percent-encoded and `.`/`..` are rejected, so a value cannot walk out of the operation's own path.
- **Container**: non-root user, `read_only`, `cap_drop: [ALL]`, `no-new-privileges`, and a TCP health check in `docker-compose.yml`. The base image is pinned by digest. Set `OMADA_MCP_BIND=127.0.0.1` to keep the published port off the LAN.
- **Supply chain** (CI on main): the pushed image carries SBOM and provenance attestations and is signed with keyless cosign by digest. Actions are pinned by commit SHA.

## Talking to the controller

`OMADA_VERIFY_SSL` defaults to `false` because controllers ship a self-signed certificate. That leaves the `client_secret` exchange open to interception on the LAN. To turn verification on, either install a trusted certificate on the controller and set `OMADA_VERIFY_SSL=true`, or export the controller's CA and set `OMADA_CA_BUNDLE=/path/to/ca.pem`. Hostnames are kept in the URL, so certificate name checks work. The connection is forced to IPv4 when the host has an IPv4 address (mDNS names often advertise an unroutable IPv6 one); IPv6-only hosts work unchanged. `HTTP_PROXY`, `HTTPS_PROXY` and `NO_PROXY` are honored.

Not built in: **transport encryption**. This server speaks plain HTTP, so the bearer token travels in cleartext unless you add TLS yourself:

- **Reverse proxy** (Caddy, nginx, Traefik) in front of it, terminating TLS. Caddy gets you automatic HTTPS in about 3 lines of Caddyfile.
- **Overlay network** (Tailscale, WireGuard) instead of exposing port 8000 to the LAN at all. Then "untrusted LAN" stops being the threat model.

Pick one if your LAN has devices you don't fully trust. On a small, single-user home network, the bearer token alone is a reasonable floor, not the ceiling.

### Tailscale, in practice

If the host already runs Tailscale (`tailscale up`), the simplest path is to change nothing: `docker-compose.yml` still publishes `8000` to the LAN, but from another tailnet device just connect to the host's MagicDNS name instead of its LAN IP:

```bash
claude mcp add --transport http omada http://your-host.your-tailnet.ts.net:8000/mcp \
  --header "Authorization: Bearer $OMADA_MCP_AUTH_TOKEN"
```

Traffic between tailnet devices is already WireGuard-encrypted, so this also solves the cleartext-bearer-token problem above without a reverse proxy. `OMADA_MCP_AUTH_TOKEN` still applies, Tailscale controls who's on the tailnet, not who can call the server.

To stop the port from being reachable on the LAN at all (tailnet-only), bind it to loopback and put a Tailscale sidecar in front:

```yaml
services:
  omada-mcp:
    image: samhaq/omada-controller-mcp:latest
    ports:
      - "127.0.0.1:8000:8000"   # was "8000:8000"
    environment:
      # ...unchanged
    restart: unless-stopped

  tailscale:
    image: tailscale/tailscale:latest
    hostname: omada-mcp
    environment:
      TS_AUTHKEY: ${TS_AUTHKEY:?set TS_AUTHKEY in .env, generate one at https://login.tailscale.com/admin/settings/keys}
      TS_EXTRA_ARGS: --advertise-tags=tag:server
    network_mode: service:omada-mcp
    volumes:
      - tailscale-state:/var/lib/tailscale
    cap_add: [NET_ADMIN]
    restart: unless-stopped

volumes:
  tailscale-state:
```

`network_mode: service:omada-mcp` puts the sidecar on the same network namespace, so `omada-mcp`'s `127.0.0.1:8000` is only reachable through the sidecar's tailnet interface, not the LAN.

## Credentials

Never hardcode `OMADA_CLIENT_ID` / `OMADA_CLIENT_SECRET`, and never pass them as CLI args (visible in `ps`/process listings). In priority order:

1. `OMADA_CLIENT_ID` / `OMADA_CLIENT_SECRET` env vars.
2. `OMADA_CLIENT_ID_FILE` / `OMADA_CLIENT_SECRET_FILE`, pointing at a file: the Docker/Kubernetes secrets convention, also works with a Vault agent or anything else that mounts a file.
3. `~/.omada.env`, as a last-resort local-dev fallback. It is ignored with a warning if group or other can read it (`chmod 600`), and only `OMADA_*` keys are read from it.

## Supply chain

CI runs a dependency scan (`pip-audit`) and a container image scan (Trivy, fails on fixable HIGH/CRITICAL) before every push to Docker Hub. See `.github/workflows/ci.yml`.

The Docker image doesn't install packages at build time. `scripts/build_venv_for_docker.sh` resolves and locks dependencies first, and the image ships exactly what was scanned.
