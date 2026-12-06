# Changelog

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). This project follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.2.0] - 2026-12-05

### Changed
- BREAKING: read-only by default. `call_operation` now only runs read operations and refuses writes. Set `OMADA_MCP_ALLOW_WRITES=true` to register the new `call_write_operation` tool, which carries the `destructiveHint` annotation. Existing read-only callers are unaffected.
- BREAKING: the HTTP transport refuses to start without `OMADA_MCP_AUTH_TOKEN` unless it listens on loopback only, and rejects tokens shorter than 16 characters.
- BREAKING: HTTP requests with an `Origin` header are refused with 403, as the MCP spec requires, except same-origin requests when `OMADA_MCP_ALLOWED_HOSTS` is set and loopback pages on a loopback bind. FastMCP's `auto` mode skipped the check on non-loopback connections. MCP clients send no `Origin`, so only browser-based clients on a LAN-bound server are affected. See "Upgrading to 0.2.0" in the README.
- BREAKING: `server_info` no longer returns the controller URL, and adds `operations_by_access` and `writes_enabled`.
- Tool errors are masked: only this server's own sanitized messages reach the client.
- `~/.omada.env` is ignored (with a warning) when group or other can read it, like ssh does with keys, and only `OMADA_*` keys are taken from it.
- The controller connection forces IPv4 with a custom httpx transport instead of rewriting the hostname to an IP. This is only done when the host has an IPv4 address, so IPv6-only controllers still work, and `HTTP_PROXY`/`HTTPS_PROXY`/`NO_PROXY` are applied by hand.
- Dependencies upgraded to the latest: fastmcp 4.2.7, httpx 0.29, python-dateutil 4, ruff 0.17, pytest 9.2, `uv_build` 0.13. `anyio`, `starlette` and `mcp-types` are now declared because the server imports them directly. Docker base image is `python:3.14.10-slim`, pinned by digest.

### Added
- `get_schema(name)` expands a schema that `get_operation_schema` left folded. A folded node now says so with a note instead of leaking a bare `$ref`.
- Search matches every word of the query against operation id, summary, path and tags (`wlan ssid`, `block client` returned nothing before). Results include `access`.
- Tool annotations: `readOnlyHint` on reads, `destructiveHint` on the write tool.
- Array request bodies (4 operations) are supported. Multipart uploads (9 operations) work through `files`, with object-valued parts sent as JSON parts. Checked against a real controller with requests it must reject: a JSON `config` part is accepted, a plain form field gets HTTP 415.
- Exports and downloads (non-JSON 2xx responses) return a summary: content type, size, a capped text preview, base64 only for small binaries. Checked live against a CSV and an `.xlsx` export.
- Writes ask for confirmation when the client supports elicitation (handshake-era protocol): decline or cancel sends nothing. Clients that cannot be asked are not blocked, and the audit log records `confirmation` as `accepted`, `unsupported` or `disabled`. `OMADA_MCP_CONFIRM_WRITES=false` turns it off.
- HTTP transport: after `OMADA_MCP_AUTH_FAIL_LIMIT` (default 10) failed logins per client IP per minute, the server answers 429. It runs ahead of authentication. All clients share one counter when they arrive through a proxy or Docker Desktop, see `docs/SECURITY.md`.
- Non-JSON error pages from the controller (400, 415) now include a short text snippet, so a malformed multipart request says what is missing.
- `OMADA_MCP_BIND` in `docker-compose.yml` sets the host address the port is published on.
- Release workflow: SBOM and provenance attestations on the pushed image, and keyless cosign signing by digest. Actions updated to their latest releases (still pinned by SHA).
- Results over `OMADA_MCP_MAX_RESPONSE_BYTES` (default 500000) are cut off.
- `OMADA_CA_BUNDLE` turns TLS verification on against the controller's own CA. `OMADA_VERIFY_SSL=true` now works (the old hostname-to-IP rewrite made it impossible).
- `OMADA_BASE_URL`, `OMADA_MCP_AUTH_TOKEN` and the rest of the config are read from `~/.omada.env` too (they were read before it was loaded).
- Docker: health check, read-only root filesystem, dropped capabilities. CI: actions pinned to commit SHAs, read-only token permissions, pinned `pip-audit`.

### Fixed
- `import omada_client.models` failed: two spec schemas differing only by case (`Client Lock To AP Setting` and `Client Lock To Ap Setting`) produced the same class name. `openapi/generator-config.yml` renames the second to `ClientLockToApSettingDup`, and `tests/test_sdk.py` imports every generated module so a collision can't return unnoticed.
- `scripts/regenerate.sh` deleted `src/omada_client` before generating, so a failed run left no SDK. It now generates into a temp dir first and swaps after. The generator is pinned (`openapi-python-client@0.30.0`).
- The SDK was regenerated with the pinned generator (about 6,000 files changed). The visible differences are the HTTP library (`httpx` became `httpx2`) and `typing.Self` replacing `typing_extensions.Self`. `httpx2` is now a direct dependency and `typing-extensions` is dropped. The spec's `OperationResponseGatewayInfo` schema still fails to generate (dangling `GatewayInfo` reference in the controller's spec), so that one model is absent.
- State-changing GET operations (`stopPackageCapture`, `refreshDnsCacheListTemplate`) are classed as writes, not reads.
- The audit log wrote full request bodies (Wi-Fi PSKs, RADIUS secrets) to stderr. It now logs argument names only.
- A path parameter of `..` could walk to another controller path. Rejected.
- An access token the controller rejected early (restart, revocation) kept failing every call until its local expiry. The server now fetches a new token and replays the call once on errorCode -44112 or -44113. Token fetches are serialized.
- A non-ASCII bearer token returned HTTP 500 instead of 401.
- `docker-compose.yml` now forwards `OMADA_MCP_ALLOWED_HOSTS` and `OMADA_MCP_RATE_LIMIT`.
- Docs overstated rate limiting and Host validation. Corrected in `docs/SECURITY.md`.
- `list_devices` returned HTTP 400 on a real controller: it called `GET /openapi/v1/{omadacId}/devices`, which is `searchGlobalDevice` and requires a `searchKey` query param. It now walks every site (paged) and calls `getDeviceList` per site with `page`/`pageSize`, tagging each device with `siteId` and `siteName`.
- `OmadaSession.request()` raised a bare `httpx.HTTPStatusError` on a 4xx/5xx, hiding the controller's own error. It now raises `RuntimeError` with the controller's `errorCode`, HTTP status, and `msg` (e.g. "Omada API error -1001 (HTTP 400) on <path>: Invalid request parameters."), or "HTTP <code>, non-JSON body" when the response isn't JSON. Never includes the access token.
- `build_request_path()` let a caller-supplied `omadacId` in `path_params` override the session's own id. An agent passing `omadacId=""` got "-7131 Controller ID not exist." It now always fills `omadacId` from the session.

## [0.1.0] - 2026-09-19

Initial release.

### Added
- MCP server exposing the Omada Open API via 7 meta-tools (`search_operations`, `get_operation_schema`, `call_operation`, `refresh_catalog`, `server_info`, `list_sites`, `list_devices`), instead of one tool per operation.
- Operation catalog built from the controller's own live OpenAPI spec at startup, with a bundled fallback snapshot.
- Typed Python SDK (`omada_client`), generated from the same spec.
- Auth shim (`omada_auth`) for Omada's non-standard client-credentials flow, with env var, `*_FILE` (Docker/K8s secrets), and `~/.omada.env` credential sources.
- Zero-trust controls on the HTTP transport: bearer token auth, rate limiting, DNS-rebinding/Host header protection, structured audit logging.
- Docker image with no install step at build time (dependencies resolved and scanned ahead of time).
- CI: tests, dependency scan (`pip-audit`), container image scan (Trivy), push to Docker Hub.
- MIT license.

[0.2.0]: https://github.com/samhaque/omada-controller-mcp/releases/tag/v0.2.0
[0.1.0]: https://github.com/samhaque/omada-controller-mcp/releases/tag/v0.1.0
