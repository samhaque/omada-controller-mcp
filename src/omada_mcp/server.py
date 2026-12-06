"""MCP server exposing a TP-Link Omada controller's Open API.

Design: 2000+ non-deprecated, non-MSP operations exist across Omada API
versions and firmware releases (call server_info for this controller's exact
count). Registering one MCP tool per operation would put thousands of tool
schemas in every request's context before the agent asks anything. Instead
this server exposes a small, fixed set of meta-tools backed by an operation
catalog built from the controller's own live OpenAPI spec:

- search_operations    find candidate operations by keyword
- get_operation_schema fetch one operation's parameters/body schema on demand
- get_schema           expand a named schema the depth limit left folded
- call_operation       invoke a READ operation (readOnlyHint)
- call_write_operation invoke a WRITE operation (destructiveHint); only
                       registered when OMADA_MCP_ALLOW_WRITES=true
- refresh_catalog      re-fetch the live spec after a firmware upgrade
- server_info          which spec is loaded (live vs bundled, version, count)

Two curated convenience tools (list_sites, list_devices) cover the two most
common first questions without a search round-trip.

Trust model: the server reads and writes with its own client-credentials
session, so whoever can reach its transport acts as that Omada app. Writes
are therefore off by default, and enforced server-side: call_operation
refuses any operation classified as a write (see catalog.classify), and the
write tool does not exist unless enabled. Tool annotations let MCP clients
prompt for approval, but they are hints, the server-side check is the guard.
For a guarantee the controller itself enforces, give the Omada client app a
view-only role. Bearer token auth, Host/Origin validation, rate limiting and
an argument-key audit log (never argument values: bodies carry Wi-Fi PSKs and
RADIUS secrets) apply on the HTTP transport. Transport encryption is not this
server's job: put a reverse proxy or an overlay network (Tailscale,
WireGuard) in front of it, see docs/SECURITY.md.

Importing this module reads no environment and touches no network, so tests
and `fastmcp dev` inspection work without credentials. main() loads config,
builds the session and catalog, then builds the server.
"""

from __future__ import annotations

import functools
import hmac
import inspect
import json
import logging
import os
import sys
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import anyio.to_thread
import fastmcp
import mcp_types as mt
from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.auth import AccessToken, TokenVerifier
from fastmcp.server.elicitation import AcceptedElicitation
from fastmcp.server.middleware import Middleware
from fastmcp.server.middleware.rate_limiting import RateLimitingMiddleware
from fastmcp.server.middleware.response_limiting import ResponseLimitingMiddleware
from starlette.middleware import Middleware as ASGIMiddleware

from omada_auth.auth import DEFAULT_ENV_FILE, OmadaSession, _env_or_file, load_env_file
from omada_mcp import catalog as cat

MIN_AUTH_TOKEN_LENGTH = 16
_LOOPBACK_HOSTS = ("127.0.0.1", "localhost", "::1")
_audit_logger = logging.getLogger("omada_mcp.audit")


@dataclass(frozen=True)
class Config:
    base_url: str = "https://your-controller.local:8043"
    verify: bool | str = False  # True, False, or a CA bundle path
    auth_token: str = ""
    rate_limit_per_second: float = 20.0
    allowed_hosts: tuple[str, ...] = ()
    allow_writes: bool = False
    # Ask the user to confirm each write when their client supports elicitation.
    confirm_writes: bool = True
    max_response_bytes: int = 500_000
    # Failed (401) requests per client IP per minute before a 429. 0 disables.
    auth_fail_limit: int = 10


def _flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in ("1", "true", "yes")


def load_config() -> Config:
    """Read configuration from the environment (call after load_env_file)."""
    ca_bundle = os.environ.get("OMADA_CA_BUNDLE", "").strip()
    if ca_bundle and not os.path.isfile(ca_bundle):
        raise SystemExit(f"OMADA_CA_BUNDLE is not a file: {ca_bundle}")
    return Config(
        base_url=os.environ.get("OMADA_BASE_URL", Config.base_url),
        verify=ca_bundle or _flag("OMADA_VERIFY_SSL"),
        auth_token=_env_or_file("OMADA_MCP_AUTH_TOKEN").strip(),
        rate_limit_per_second=float(os.environ.get("OMADA_MCP_RATE_LIMIT", "20")),
        allowed_hosts=tuple(
            h.strip() for h in os.environ.get("OMADA_MCP_ALLOWED_HOSTS", "").split(",") if h.strip()
        ),
        allow_writes=_flag("OMADA_MCP_ALLOW_WRITES"),
        confirm_writes=os.environ.get("OMADA_MCP_CONFIRM_WRITES", "true").strip().lower()
        not in ("0", "false", "no"),
        max_response_bytes=int(os.environ.get("OMADA_MCP_MAX_RESPONSE_BYTES", "500000")),
        auth_fail_limit=int(os.environ.get("OMADA_MCP_AUTH_FAIL_LIMIT", "10")),
    )


class _StaticBearerAuth(TokenVerifier):
    """Single shared-secret bearer token, for a home-LAN deployment.

    Not OAuth - just a constant-time comparison against one token from
    OMADA_MCP_AUTH_TOKEN. Enough to stop "anyone on the LAN segment" from
    driving the Omada API with no credential of their own; not intended to
    substitute for network segmentation.
    """

    def __init__(self, token: str) -> None:
        super().__init__()
        self._token = token.encode()

    async def verify_token(self, token: str) -> AccessToken | None:
        # Compare bytes: compare_digest raises TypeError on non-ASCII str,
        # which would surface as an HTTP 500 instead of a 401.
        if not hmac.compare_digest(token.encode(), self._token):
            return None
        return AccessToken(token=token, client_id="omada-mcp-lan", scopes=[])


class FailedAuthLimiter:
    """ASGI middleware: after N 401s from one client IP within a minute, answer 429.

    Sits in front of authentication, which the tool-call rate limiter cannot:
    it only sees requests that already carried a valid token. Keyed on the
    TCP peer address, never X-Forwarded-For (a client can forge that). Behind
    a reverse proxy every client shares the proxy's address, so one bad actor
    would block everyone: raise OMADA_MCP_AUTH_FAIL_LIMIT or set 0 and limit
    at the proxy instead. State is per process and in memory.
    """

    def __init__(
        self,
        app: Any,
        max_failures: int = 10,
        window: float = 60.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.app = app
        self.max_failures = max_failures
        self.window = window
        self.clock = clock
        self._failures: dict[str, deque[float]] = {}

    def _recent(self, host: str) -> deque[float]:
        q = self._failures.setdefault(host, deque())
        cutoff = self.clock() - self.window
        while q and q[0] <= cutoff:
            q.popleft()
        if not q:
            del self._failures[host]  # no entry per past visitor, forever
            q = deque()
        return q

    async def __call__(self, scope: Any, receive: Any, send: Any) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        host = (scope.get("client") or ("unknown", 0))[0]
        if len(self._failures) > 1024:  # IPs that failed once and never came back
            for stale in [h for h in self._failures if h != host]:
                self._recent(stale)
        if len(self._recent(host)) >= self.max_failures:
            retry = str(int(self.window))
            await send(
                {
                    "type": "http.response.start",
                    "status": 429,
                    "headers": [(b"content-type", b"text/plain"), (b"retry-after", retry.encode())],
                }
            )
            await send({"type": "http.response.body", "body": b"too many failed requests"})
            return

        async def watch(message: Any) -> None:
            if message["type"] == "http.response.start" and message["status"] == 401:
                self._failures.setdefault(host, deque()).append(self.clock())
            await send(message)

        await self.app(scope, receive, watch)


class AuditMiddleware(Middleware):
    """One log line per tool call: what was asked, never the values sent.

    Request bodies carry Wi-Fi PSKs, RADIUS secrets and admin passwords, and
    file uploads carry certificates, so only argument *keys* are logged, plus
    the operation id and path params (identifiers like siteId or a MAC).
    """

    @staticmethod
    def _entry(context: Any) -> dict[str, Any]:
        # Never let logging raise: malformed arguments (a string where a dict
        # belongs) must reach tool validation and come back as a normal error.
        try:
            args = context.message.arguments or {}

            def keys(v: Any) -> list[str] | None:
                return sorted(map(str, v))[:50] if isinstance(v, dict) else None

            path_params = args.get("path_params")
            body = args.get("body")
            return {
                "tool": str(context.message.name)[:64],
                "operation_id": str(args.get("operation_id"))[:128],
                "path_params": {str(k)[:32]: str(v)[:64] for k, v in path_params.items()}
                if isinstance(path_params, dict)
                else None,
                "query_keys": keys(args.get("query_params")),
                "body_keys": keys(body),
                "body_items": len(body) if isinstance(body, list) else None,
                "file_fields": keys(args.get("files")),
            }
        except Exception:
            return {"malformed": True}

    async def on_call_tool(self, context: Any, call_next: Callable[[Any], Any]) -> Any:
        entry = self._entry(context)
        start = time.monotonic()
        try:
            result = await call_next(context)
        except Exception as e:
            # Type only: a controller's error msg can echo the value that was
            # sent (a PSK that failed validation). The client still gets the text.
            entry.update(outcome="error", error=type(e).__name__)
            raise
        else:
            entry["outcome"] = "ok"
            return result
        finally:
            entry["ms"] = round((time.monotonic() - start) * 1000)
            _audit_logger.info(json.dumps(entry, default=str))


session: OmadaSession
_catalog: cat.Catalog
_cfg: Config = Config()

_READ = {"read_only_hint": True, "destructive_hint": False, "idempotent_hint": True}


def _report_errors(fn: Callable[..., Any]) -> Callable[..., Any]:
    """Pass our own sanitized errors to the client, hide everything else.

    The server runs with mask_error_details, so only a ToolError's message
    reaches the client. RuntimeError/ValueError from auth.py and catalog.py
    are already scrubbed of tokens and secrets. Works for sync and async tools.
    """

    def translate(e: Exception) -> ToolError | None:
        if isinstance(e, RuntimeError | ValueError):
            return ToolError(str(e))
        if isinstance(e, NameError) and e.name in ("session", "_catalog"):
            return ToolError("server not started: launch it with omada-mcp (main())")
        return None

    if inspect.iscoroutinefunction(fn):

        @functools.wraps(fn)
        async def awrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                return await fn(*args, **kwargs)
            except (RuntimeError, ValueError, NameError) as e:
                err = translate(e)
                if err is None:
                    raise
                raise err from None

        return awrapper

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return fn(*args, **kwargs)
        except (RuntimeError, ValueError, NameError) as e:
            err = translate(e)
            if err is None:
                raise
            raise err from None

    return wrapper


def _startup(cfg: Config) -> None:
    """Build the session and operation catalog (needs credentials and a controller)."""
    global session, _catalog, _cfg
    _cfg = cfg
    session = OmadaSession(base_url=cfg.base_url, verify_ssl=cfg.verify)
    spec, source = cat.load_spec(session.base_url, session.verify_ssl)
    _catalog = cat.build_catalog(spec, source)


def _get_operation(operation_id: str) -> cat.Operation:
    op = _catalog.operations.get(operation_id)
    if op is None:
        raise ValueError(
            f"unknown operation_id {operation_id!r}; use search_operations to find one"
        )
    return op


def _dispatch(
    op: cat.Operation,
    path_params: dict[str, Any] | None,
    query_params: dict[str, Any] | None,
    body: Any,
    files: dict[str, Any] | None,
) -> Any:
    if files and op.body_content_type != "multipart/form-data":
        raise ValueError(f"{op.operation_id} does not take a file upload")
    if op.body_content_type == "multipart/form-data" and not files:
        raise ValueError(f"{op.operation_id} is a multipart upload: pass files")
    path = cat.build_request_path(op, session.omadac_id, path_params or {})
    return session.request(op.method, path, **cat.build_call_kwargs(query_params, body, files))


@_report_errors
def server_info() -> dict[str, Any]:
    """Report which Omada API spec this server is running against."""
    counts: dict[str, int] = {"read": 0, "write": 0}
    for op in _catalog.operations.values():
        counts[op.access] += 1
    return {
        "spec_source": _catalog.source,
        "api_version": _catalog.version,
        "operation_count": len(_catalog.operations),
        "operations_by_access": counts,
        "writes_enabled": _cfg.allow_writes,
    }


@_report_errors
def refresh_catalog() -> dict[str, Any]:
    """Re-fetch the controller's live OpenAPI spec and rebuild the operation catalog.

    Call this after a controller firmware upgrade to pick up new/changed/
    removed endpoints without restarting this server.
    """
    global _catalog
    spec, source = cat.load_spec(session.base_url, session.verify_ssl)
    _catalog = cat.build_catalog(spec, source)
    return server_info()


@_report_errors
def search_operations(query: str, limit: int = 20) -> list[dict[str, Any]]:
    """Search this controller's Omada API operations by keyword.

    Every word in the query must match the operation id, summary, path or
    tag, e.g. "client", "reboot", "wlan ssid", "block client". Returns
    operation_id, method, access ("read" or "write"), path and summary. Reads
    run through call_operation, writes through call_write_operation. Call
    get_operation_schema on one before calling it if its parameters aren't
    obvious from the summary.
    """
    return cat.search(_catalog, query, limit=limit)


@_report_errors
def get_operation_schema(operation_id: str) -> dict[str, Any]:
    """Get one operation's method, path, parameters, and request body schema.

    A body schema node like {"$ref": ..., "note": "not expanded"} can be
    expanded with get_schema.
    """
    op = _get_operation(operation_id)
    return {
        "operation_id": op.operation_id,
        "method": op.method,
        "access": op.access,
        "tags": list(op.tags),
        "path": op.path,
        "summary": op.summary,
        "parameters": op.parameters,
        "request_body_content_type": op.body_content_type,
        "request_body_schema": op.request_body_schema,
    }


@_report_errors
def get_schema(name: str, depth: int = 4) -> Any:
    """Expand a named schema, e.g. the one a "not expanded" note in an operation schema names."""
    return cat.get_schema(_catalog, name, depth=depth)


@_report_errors
def call_operation(
    operation_id: str,
    path_params: dict[str, Any] | None = None,
    query_params: dict[str, Any] | None = None,
    body: dict[str, Any] | list[Any] | None = None,
) -> Any:
    """Call a READ Omada API operation by its operation_id. Never changes anything.

    omadacId is filled in automatically. Other path parameters (e.g.
    siteId, apMac) go in path_params; query-string parameters in
    query_params; a JSON body (some read queries are POSTs) in body. Use
    get_operation_schema first if unsure what an operation needs. An
    operation whose access is "write" is refused here.
    """
    op = _get_operation(operation_id)
    if op.access != "read":
        hint = (
            "use call_write_operation"
            if _cfg.allow_writes
            else "writes are disabled on this server (set OMADA_MCP_ALLOW_WRITES=true to enable)"
        )
        raise ValueError(f"{operation_id} is a write operation ({op.method}): {hint}")
    return _dispatch(op, path_params, query_params, body, None)


async def _confirm_write(
    ctx: Context | None, op: cat.Operation, path_params: dict[str, Any] | None, body: Any
) -> str:
    """Ask the user to confirm a write, when their client can be asked.

    Opportunistic: a client without elicitation (or on a protocol era with no
    server-to-client requests) is not blocked, since requiring it would make
    writes impossible from such clients. The client's own destructiveHint
    prompt is the fallback. Returns "accepted", "unsupported" or "disabled";
    a decline or cancel raises.
    """
    if not _cfg.confirm_writes:
        return "disabled"
    if ctx is None:
        return "unsupported"
    keys = sorted(body) if isinstance(body, dict) else None
    message = (
        f"{op.summary or op.operation_id}\n{op.method} {op.operation_id}"
        f"{' ' + json.dumps(path_params, default=str)[:200] if path_params else ''}"
        f"{' with fields ' + ', '.join(keys[:20]) if keys else ''}\nRun it?"
    )
    try:
        wants = mt.ClientCapabilities(elicitation=mt.ElicitationCapability())
        if not ctx.session.check_client_capability(wants):
            return "unsupported"
        result = await ctx.elicit(message, response_type=bool)
    except ToolError:
        return "unsupported"  # no back-channel (newer protocol era, background task)
    if isinstance(result, AcceptedElicitation) and result.data:
        return "accepted"
    raise ValueError(f"{op.operation_id} was not confirmed by the user, nothing was sent")


@_report_errors
async def call_write_operation(
    operation_id: str,
    path_params: dict[str, Any] | None = None,
    query_params: dict[str, Any] | None = None,
    body: dict[str, Any] | list[Any] | None = None,
    files: dict[str, Any] | None = None,
    ctx: Context | None = None,
) -> Any:
    """Call a WRITE Omada API operation (create, modify, delete, reboot, ...).

    This changes the network and can be hard to undo, so confirm with the
    user first. Same arguments as call_operation. For a multipart upload,
    files maps the form field to {"filename", "content_base64",
    "content_type"}; a dict body then supplies the other parts (object values
    are sent as JSON parts). Read operations are refused here, use
    call_operation. If the client supports it, the user is also asked to
    confirm before anything is sent.
    """
    if not _cfg.allow_writes:
        raise ValueError("writes are disabled on this server (set OMADA_MCP_ALLOW_WRITES=true)")
    op = _get_operation(operation_id)
    if op.access != "write":
        raise ValueError(f"{operation_id} is a read operation: use call_operation")
    confirmation = await _confirm_write(ctx, op, path_params, body)
    _audit_logger.info(
        json.dumps(
            {"event": "write", "operation_id": operation_id[:128], "confirmation": confirmation}
        )
    )
    # Tools are plain sync code (blocking httpx), so keep them off the event loop.
    return await anyio.to_thread.run_sync(_dispatch, op, path_params, query_params, body, files)


@_report_errors
def list_sites(page: int = 1, page_size: int = 100) -> Any:
    """List sites this controller manages."""
    return session.request(
        "GET",
        f"/openapi/v1/{session.omadac_id}/sites",
        params={"page": page, "pageSize": page_size},
    )


def _all_pages(path: str, page_size: int) -> list[dict[str, Any]]:
    """Every row of a paged Omada list endpoint ({totalRows, data: [...]})."""
    rows: list[dict[str, Any]] = []
    page = 1
    while True:
        result = session.request("GET", path, params={"page": page, "pageSize": page_size})
        data = (result or {}).get("data") or []
        rows.extend(data)
        total = (result or {}).get("totalRows")
        if not data or (len(rows) >= total if total is not None else len(data) < page_size):
            return rows
        page += 1


@_report_errors
def list_devices(page_size: int = 1000) -> list[dict[str, Any]]:
    """List all managed devices (access points, switches, gateways) across every site.

    Each device carries the siteId and siteName it belongs to.
    """
    # GET /{omadacId}/devices (searchGlobalDevice) requires a searchKey and
    # 400s without one, so walk the sites and page getDeviceList instead.
    base = f"/openapi/v1/{session.omadac_id}/sites"
    return [
        {**device, "siteId": site["siteId"], "siteName": site.get("name")}
        for site in _all_pages(base, page_size)
        for device in _all_pages(f"{base}/{site['siteId']}/devices", page_size)
    ]


def build_server(cfg: Config) -> FastMCP:
    """Assemble the FastMCP app: tools, annotations, auth and middleware."""
    server = FastMCP(
        name="omada",
        instructions=(
            "Query and manage a TP-Link Omada SDN controller on the local LAN. "
            "Start with list_sites/list_devices for common questions, or "
            "search_operations to find any other operation this controller "
            "supports, then get_operation_schema before calling an unfamiliar one. "
            "Read operations go through call_operation. "
            + (
                "Writes go through call_write_operation, which changes the network: "
                "confirm with the user first."
                if cfg.allow_writes
                else "This server is read-only: write operations are disabled."
            )
        ),
        auth=_StaticBearerAuth(cfg.auth_token) if cfg.auth_token else None,
        mask_error_details=True,
        middleware=[
            RateLimitingMiddleware(
                max_requests_per_second=cfg.rate_limit_per_second, global_limit=False
            ),
            AuditMiddleware(),
            ResponseLimitingMiddleware(
                max_size=cfg.max_response_bytes,
                truncation_suffix=(
                    "\n\n[Response cut off: too large. Ask for less: pass page/pageSize or "
                    "other filters in query_params, or a narrower operation.]"
                ),
                tools=["call_operation", "call_write_operation", "list_devices"],
            ),
        ],
    )
    for fn in (search_operations, get_operation_schema, get_schema, server_info, list_sites):
        server.tool(fn, annotations=_READ)
    server.tool(list_devices, annotations=_READ)
    server.tool(call_operation, annotations={**_READ, "open_world_hint": True})
    server.tool(
        refresh_catalog,
        annotations={"read_only_hint": False, "destructive_hint": False, "idempotent_hint": True},
    )
    if cfg.allow_writes:
        server.tool(
            call_write_operation,
            annotations={
                "read_only_hint": False,
                "destructive_hint": True,
                "open_world_hint": True,
            },
        )
    return server


# For `fastmcp dev`/inspection only: read-only, no auth, no network. main()
# builds the real one from the environment.
mcp = build_server(Config())


def _check_http_auth(cfg: Config) -> None:
    if not cfg.auth_token:
        if fastmcp.settings.host in _LOOPBACK_HOSTS:
            print(
                "warning: OMADA_MCP_AUTH_TOKEN not set, the HTTP endpoint is unauthenticated "
                "(loopback only).",
                file=sys.stderr,
            )
            return
        raise SystemExit(
            "refusing to serve HTTP beyond loopback without OMADA_MCP_AUTH_TOKEN "
            "(generate one with: openssl rand -hex 32)"
        )
    if len(cfg.auth_token) < MIN_AUTH_TOKEN_LENGTH:
        raise SystemExit(
            f"OMADA_MCP_AUTH_TOKEN is shorter than {MIN_AUTH_TOKEN_LENGTH} characters "
            "(generate one with: openssl rand -hex 32)"
        )


def http_run_kwargs(cfg: Config) -> dict[str, Any]:
    """HTTP-only kwargs for run()/http_app(), passing them under stdio would raise.

    The MCP spec says servers MUST answer a bad Origin with 403. FastMCP's
    "auto" mode only checks a request when the connection arrived on a loopback
    address, so on a 0.0.0.0 bind a LAN client would skip both checks. The
    empty allowed_origins list (not None) switches Origin checking on for every
    request: any browser-style Origin is refused, tool clients send none. Host
    checking stays as before: only with OMADA_MCP_ALLOWED_HOSTS (a non-empty
    allowlist switches strict mode on), so reaching the server by LAN name
    needs no setup.
    """
    limiter = (
        [ASGIMiddleware(FailedAuthLimiter, max_failures=cfg.auth_fail_limit)]
        if cfg.auth_fail_limit > 0
        else None
    )
    return {
        "host_origin_protection": True if cfg.allowed_hosts else "auto",
        "allowed_hosts": list(cfg.allowed_hosts) or None,
        "allowed_origins": [],
        "middleware": limiter,
    }


def main() -> None:
    # Before any config is read, so OMADA_BASE_URL, OMADA_MCP_AUTH_TOKEN and
    # friends can live in ~/.omada.env like the client credentials do.
    load_env_file(DEFAULT_ENV_FILE)
    cfg = load_config()
    http = fastmcp.settings.transport in ("http", "streamable-http", "sse")
    if http:
        _check_http_auth(cfg)
    if not cfg.base_url.startswith("https://"):
        print(
            "warning: OMADA_BASE_URL is not https, the client secret would travel in cleartext.",
            file=sys.stderr,
        )
    _startup(cfg)
    logging.basicConfig(level=logging.INFO, stream=sys.stderr)
    # httpx logs every request URL at INFO, which would put path params and
    # query strings (MACs, site ids) in the logs next to the audit lines.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    server = build_server(cfg)
    if http:
        server.run(**http_run_kwargs(cfg))
    else:
        server.run()


if __name__ == "__main__":
    main()
