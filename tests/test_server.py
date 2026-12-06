"""Self-check for omada_mcp.server: the read/write guard, annotations, audit log
redaction, error masking and config. No live controller: a fake session stands in.

Run: uv run pytest tests/test_server.py
"""

from __future__ import annotations

import asyncio
import json
import logging
import os

import fastmcp
import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from omada_mcp import catalog as cat
from omada_mcp import server

SPEC = {
    "components": {
        "schemas": {
            "Deep": {"type": "object", "properties": {"x": {"$ref": "#/components/schemas/Leaf"}}},
            "Leaf": {"type": "object", "properties": {"y": {"type": "string"}}},
        }
    },
    "paths": {
        "/openapi/v1/{omadacId}/sites/{siteId}/clients": {
            "get": {
                "operationId": "getClients",
                "tags": ["Client"],
                "summary": "List clients",
                "parameters": [
                    {"name": "siteId", "in": "path", "required": True, "schema": {"type": "string"}}
                ],
            }
        },
        "/openapi/v1/{omadacId}/sites/{siteId}/stats": {
            "post": {
                "operationId": "getStats",
                "tags": ["Monitor"],
                "summary": "Statistics query (a POST that only reads)",
                "parameters": [
                    {"name": "siteId", "in": "path", "required": True, "schema": {"type": "string"}}
                ],
            }
        },
        "/openapi/v1/{omadacId}/sites/{siteId}/ssids": {
            "post": {
                "operationId": "createSsid",
                "tags": ["Wireless Network"],
                "summary": "Create SSID",
                "parameters": [
                    {"name": "siteId", "in": "path", "required": True, "schema": {"type": "string"}}
                ],
                "requestBody": {
                    "content": {"application/json": {"schema": {"type": "object"}}},
                },
            }
        },
        "/openapi/v1/{omadacId}/portal/upload": {
            "post": {
                "operationId": "uploadPortalPic",
                "tags": ["Portal"],
                "summary": "Upload portal picture",
                "parameters": [],
                "requestBody": {
                    "content": {"multipart/form-data": {"schema": {"type": "object"}}},
                },
            }
        },
    },
}
SECRET = "SUPERSECRETPSK-9f3a"


class FakeSession:
    omadac_id = "OC"
    base_url = "https://controller.test"
    verify_ssl = False

    def __init__(self) -> None:
        self.calls: list[tuple] = []
        self.error: Exception | None = None

    def request(self, method, path, **kwargs):
        self.calls.append((method, path, kwargs))
        if self.error:
            raise self.error
        return {"ok": True}


@pytest.fixture
def fake(monkeypatch):
    fake = FakeSession()
    monkeypatch.setattr(server, "session", fake, raising=False)
    monkeypatch.setattr(server, "_catalog", cat.build_catalog(SPEC, "test"), raising=False)
    monkeypatch.setattr(server, "_cfg", server.Config(), raising=False)
    return fake


def _write(*args, **kwargs):
    return asyncio.run(server.call_write_operation(*args, **kwargs))


def _enable_writes(monkeypatch):
    monkeypatch.setattr(server, "_cfg", server.Config(allow_writes=True))


def _client_call(cfg: server.Config, tool: str, args: dict):
    async def go():
        async with Client(server.build_server(cfg)) as c:
            return await c.call_tool(tool, args)

    return asyncio.run(go())


# --- read/write guard -------------------------------------------------------


def test_read_tool_runs_reads_including_read_posts(fake):
    assert server.call_operation("getClients", path_params={"siteId": "s1"}) == {"ok": True}
    assert server.call_operation("getStats", path_params={"siteId": "s1"}, body=[1, 2]) == {
        "ok": True
    }
    method, path, kwargs = fake.calls[-1]
    assert (method, path, kwargs["json"]) == ("POST", "/openapi/v1/OC/sites/s1/stats", [1, 2])


def test_read_tool_refuses_writes_even_when_writes_enabled(fake, monkeypatch):
    with pytest.raises(ToolError, match="disabled"):
        server.call_operation("createSsid", path_params={"siteId": "s1"}, body={})
    _enable_writes(monkeypatch)
    with pytest.raises(ToolError, match="call_write_operation"):
        server.call_operation("createSsid", path_params={"siteId": "s1"}, body={})
    assert fake.calls == [], "a refused call must never reach the controller"


def test_write_tool_refuses_when_disabled_and_refuses_reads(fake, monkeypatch):
    with pytest.raises(ToolError, match="disabled"):
        _write("createSsid", path_params={"siteId": "s1"}, body={})
    _enable_writes(monkeypatch)
    with pytest.raises(ToolError, match="use call_operation"):
        _write("getClients", path_params={"siteId": "s1"})
    assert fake.calls == []
    _write("createSsid", path_params={"siteId": "s1"}, body={"name": "x"})
    assert fake.calls[-1][0] == "POST"


def test_multipart_requires_files_and_files_need_multipart(fake, monkeypatch):
    _enable_writes(monkeypatch)
    with pytest.raises(ToolError, match="pass files"):
        _write("uploadPortalPic")
    with pytest.raises(ToolError, match="does not take a file"):
        _write("createSsid", path_params={"siteId": "s"}, files={"file": {"filename": "a"}})
    _write(
        "uploadPortalPic",
        files={
            "file": {"filename": "a.png", "content_base64": "aGk=", "content_type": "image/png"}
        },
    )
    assert fake.calls[-1][2]["files"] == {"file": ("a.png", b"hi", "image/png")}
    kwargs = cat.build_call_kwargs(
        None,
        {"config": {"name": "ldap"}, "note": "x"},
        {"f": {"filename": "c", "content_base64": "aGk="}},
    )
    assert kwargs["data"] == {"note": "x"}
    assert kwargs["files"]["config"] == (None, '{"name": "ldap"}', "application/json")


def test_classify_fails_closed_on_the_real_spec():
    spec = json.load(open("openapi/controller-spec.json"))
    catalog = cat.build_catalog(spec, "bundled")
    ops = catalog.operations.values()
    # State-changing GETs exist in the spec and must not pass the read guard.
    write_gets = sorted(o.operation_id for o in ops if o.method == "GET" and o.access == "write")
    assert {"stopPackageCapture", "refreshDnsCacheListTemplate"} <= set(write_gets), write_gets
    assert len(write_gets) <= 6, f"unexpectedly many GETs classed as writes: {write_gets}"
    assert not [
        o.operation_id for o in ops if o.method in ("PUT", "PATCH", "DELETE") and o.access == "read"
    ]
    read_posts = [o for o in ops if o.method == "POST" and o.access == "read"]
    assert read_posts and all(
        o.operation_id.lower().startswith(cat._READ_POST_PREFIXES)
        or o.operation_id in cat._READ_POST_IDS
        for o in read_posts
    )
    # export* POSTs that send email or schedule reports are not reads
    for oid in ("exportNowEmailV2", "exportLaterEmailV2", "refreshTopology", "blockClient"):
        assert catalog.operations[oid].access == "write", oid


# --- registration and annotations ------------------------------------------


def _tools(cfg):
    async def go():
        async with Client(server.build_server(cfg)) as c:
            return {t.name: t for t in await c.list_tools()}

    return asyncio.run(go())


def test_write_tool_exists_only_when_enabled():
    assert "call_write_operation" not in _tools(server.Config())
    assert "call_write_operation" in _tools(server.Config(allow_writes=True))


def test_annotations_split_reads_from_writes():
    tools = _tools(server.Config(allow_writes=True))
    for name in ("call_operation", "list_devices", "search_operations", "get_schema"):
        assert tools[name].annotations.read_only_hint is True, name
    write = tools["call_write_operation"].annotations
    assert write.read_only_hint is False and write.destructive_hint is True


# --- audit log: keys only, never values ------------------------------------


def test_audit_log_never_contains_argument_values(fake, monkeypatch, caplog):
    cfg = server.Config(allow_writes=True)
    monkeypatch.setattr(server, "_cfg", cfg)
    caplog.set_level(logging.INFO, logger="omada_mcp.audit")
    body = {"name": "guest", "pskSetting": {"securityKey": SECRET}}
    _client_call(
        cfg,
        "call_write_operation",
        {"operation_id": "createSsid", "path_params": {"siteId": "s1"}, "body": body},
    )
    with pytest.raises(ToolError):
        _client_call(
            cfg,
            "call_write_operation",
            {
                "operation_id": "uploadPortalPic",
                "files": {"file": {"filename": "a.pem", "content_base64": "!!not-base64" + SECRET}},
            },
        )
    logged = "\n".join(r.getMessage() for r in caplog.records)
    assert "createSsid" in logged and "pskSetting" in logged, logged
    assert SECRET not in logged
    entries = [json.loads(r.getMessage()) for r in caplog.records if r.name == "omada_mcp.audit"]
    call = next(e for e in entries if "tool" in e)
    assert call["body_keys"] == ["name", "pskSetting"] and call["outcome"] == "ok"
    assert {
        "event": "write",
        "operation_id": "createSsid",
        "confirmation": "unsupported",
    } in entries


# --- error masking ----------------------------------------------------------


def test_our_errors_reach_the_client_and_unexpected_ones_are_masked(fake):
    cfg = server.Config()
    fake.error = RuntimeError("Omada API error -1001 (HTTP 400) on /x: Invalid request parameters.")
    with pytest.raises(ToolError, match="Invalid request parameters"):
        _client_call(
            cfg, "call_operation", {"operation_id": "getClients", "path_params": {"siteId": "s"}}
        )
    fake.error = KeyError("internal-detail-should-not-leak")
    with pytest.raises(ToolError) as exc:
        _client_call(
            cfg, "call_operation", {"operation_id": "getClients", "path_params": {"siteId": "s"}}
        )
    assert "internal-detail" not in str(exc.value)


# --- search, schema -----------------------------------------------------------


def test_search_is_multiword_and_uses_tags(fake):
    ids = lambda q: [h["operation_id"] for h in server.search_operations(q)]  # noqa: E731
    assert ids("create ssid") == ["createSsid"]
    assert ids("wireless ssid") == ["createSsid"], "tag word + id word"
    assert ids("ssid reboot") == []
    assert server.search_operations("ssid")[0]["access"] == "write"


def test_unexpanded_ref_carries_a_note_and_get_schema_expands_it():
    spec = {
        "components": {
            "schemas": {
                f"L{i}": {
                    "type": "object",
                    "properties": {"n": {"$ref": f"#/components/schemas/L{i + 1}"}},
                }
                for i in range(8)
            }
        },
        "paths": {
            "/o/{omadacId}/x": {
                "post": {
                    "operationId": "deep",
                    "summary": "d",
                    "parameters": [],
                    "requestBody": {
                        "content": {
                            "application/json": {"schema": {"$ref": "#/components/schemas/L0"}}
                        }
                    },
                }
            }
        },
    }
    catalog = cat.build_catalog(spec, "t")
    node = catalog.operations["deep"].request_body_schema
    while "properties" in node:
        node = node["properties"]["n"]
    assert node["note"].startswith("not expanded") and "get_schema('L" in node["note"]
    name = node["$ref"].rsplit("/", 1)[-1]
    assert cat.get_schema(catalog, name)["type"] == "object"
    with pytest.raises(ValueError, match="unknown schema"):
        cat.get_schema(catalog, "Nope")


def test_path_params_dot_segments_are_rejected(fake):
    for bad in ("..", ".", "a\x00b"):
        with pytest.raises(ToolError, match="invalid path param"):
            server.call_operation("getClients", path_params={"siteId": bad})
    assert fake.calls == []


# --- config and startup ---------------------------------------------------------


def test_load_config_strips_token_and_reads_env_file(monkeypatch, tmp_path):
    from omada_auth.auth import load_env_file

    env = tmp_path / ".omada.env"
    env.write_text(
        "OMADA_BASE_URL=https://from-file.test:8043\nOMADA_MCP_AUTH_TOKEN=  tok-from-file  \n"
        "PYTHONPATH=/evil\n"
    )
    env.chmod(0o600)
    ca = tmp_path / "ca.pem"
    ca.write_text("x")
    monkeypatch.setattr(os, "environ", {})
    load_env_file(env)
    cfg = server.load_config()
    assert cfg.base_url == "https://from-file.test:8043"
    assert cfg.auth_token == "tok-from-file"
    assert cfg.allow_writes is False and cfg.verify is False
    assert "PYTHONPATH" not in os.environ, "only OMADA_* keys may come from the file"
    monkeypatch.setattr(
        os, "environ", {"OMADA_CA_BUNDLE": str(ca), "OMADA_MCP_ALLOW_WRITES": "true"}
    )
    cfg = server.load_config()
    assert cfg.verify == str(ca) and cfg.allow_writes is True
    monkeypatch.setattr(os, "environ", {"OMADA_CA_BUNDLE": str(tmp_path / "missing.pem")})
    with pytest.raises(SystemExit, match="not a file"):
        server.load_config()


def test_http_refuses_to_start_unsafely(monkeypatch):
    monkeypatch.setattr(fastmcp.settings, "host", "0.0.0.0")
    with pytest.raises(SystemExit, match="refusing"):
        server._check_http_auth(server.Config(auth_token=""))
    with pytest.raises(SystemExit, match="shorter"):
        server._check_http_auth(server.Config(auth_token="short"))
    server._check_http_auth(server.Config(auth_token="x" * 32))
    monkeypatch.setattr(fastmcp.settings, "host", "127.0.0.1")
    server._check_http_auth(server.Config(auth_token=""))


def test_bearer_check_handles_non_ascii_without_raising():
    auth = server._StaticBearerAuth("a" * 32)
    assert asyncio.run(auth.verify_token("é" * 32)) is None
    assert asyncio.run(auth.verify_token("a" * 32)) is not None
    assert asyncio.run(auth.verify_token("a" * 31)) is None


def test_server_info_hides_controller_url(fake):
    info = server.server_info()
    assert "controller_base_url" not in info and "controller.test" not in json.dumps(info)
    assert info["operations_by_access"] == {"read": 2, "write": 2}


# --- review follow-ups ------------------------------------------------------


def test_state_changing_get_is_refused_by_the_read_tool(monkeypatch):
    spec = {
        "paths": {
            "/o/{omadacId}/capture/stop": {
                "get": {"operationId": "stopPackageCapture", "summary": "Stop", "parameters": []}
            }
        }
    }
    monkeypatch.setattr(server, "_catalog", cat.build_catalog(spec, "t"), raising=False)
    monkeypatch.setattr(server, "session", FakeSession(), raising=False)
    monkeypatch.setattr(server, "_cfg", server.Config(), raising=False)
    with pytest.raises(ToolError, match="write operation"):
        server.call_operation("stopPackageCapture")
    assert server.session.calls == []


def test_malformed_arguments_get_a_normal_error_and_an_audit_line(fake, caplog):
    caplog.set_level(logging.INFO, logger="omada_mcp.audit")
    for bad in ({"path_params": "x"}, {"query_params": 5}):
        with pytest.raises(ToolError) as exc:
            _client_call(server.Config(), "call_operation", {"operation_id": "getClients", **bad})
        assert "Internal server error" not in str(exc.value)
    assert len([r for r in caplog.records if r.name == "omada_mcp.audit"]) == 2


def test_audit_log_omits_controller_error_text(fake, caplog):
    caplog.set_level(logging.INFO, logger="omada_mcp.audit")
    fake.error = RuntimeError(f"Omada API error -1001 on /x: bad value {SECRET}")
    with pytest.raises(ToolError, match=SECRET):  # the client may see it
        _client_call(
            server.Config(),
            "call_operation",
            {"operation_id": "getClients", "path_params": {"siteId": "s"}},
        )
    logged = "\n".join(r.getMessage() for r in caplog.records)
    assert SECRET not in logged and '"error": "ToolError"' in logged


def test_oversized_result_is_cut_off_with_a_paging_hint(fake):
    fake.request = lambda *a, **k: {"data": ["x" * 100] * 100}  # type: ignore[method-assign]
    result = _client_call(
        server.Config(max_response_bytes=500),
        "call_operation",
        {"operation_id": "getClients", "path_params": {"siteId": "s"}},
    )
    text = result.content[0].text
    assert len(text) < 800 and "pageSize" in text


def test_tools_before_startup_say_so(monkeypatch):
    monkeypatch.delattr(server, "session", raising=False)
    monkeypatch.delattr(server, "_catalog", raising=False)
    with pytest.raises(ToolError, match="server not started"):
        server.list_sites()
    with pytest.raises(ToolError, match="server not started"):
        server.search_operations("x")


def test_all_pages_stops_without_total_rows(monkeypatch):
    pages = {1: ["a", "b"], 2: ["c"]}

    class S:
        def request(self, method, path, params):
            return {"data": pages.get(params["page"], [])}

    monkeypatch.setattr(server, "session", S(), raising=False)
    assert server._all_pages("/x", 2) == ["a", "b", "c"]


# --- opportunistic confirmation ----------------------------------------------


def _write_via_client(handler, cfg, mode="legacy"):
    # "legacy" is the handshake-era protocol, the only one where a server can
    # ask the client a question mid-call. "auto" negotiates the 2026-07-28 era.
    async def go():
        client = Client(server.build_server(cfg), elicitation_handler=handler, mode=mode)
        async with client:
            return await client.call_tool(
                "call_write_operation",
                {"operation_id": "createSsid", "path_params": {"siteId": "s1"}, "body": {"n": 1}},
            )

    return asyncio.run(go())


def _writes_on(monkeypatch, **kw):
    cfg = server.Config(allow_writes=True, **kw)
    monkeypatch.setattr(server, "_cfg", cfg)
    return cfg


def test_confirmed_write_runs(fake, monkeypatch):
    from fastmcp.client.elicitation import ElicitResult

    asked = []

    async def handler(message, response_type, params, context):
        asked.append(message)
        return ElicitResult(action="accept", content={"value": True})

    _write_via_client(handler, _writes_on(monkeypatch))
    assert len(fake.calls) == 1 and "createSsid" in asked[0] and "Run it?" in asked[0]


@pytest.mark.parametrize("answer", ["decline", "cancel"])
def test_declined_write_sends_nothing(fake, monkeypatch, answer):
    from fastmcp.client.elicitation import ElicitResult

    async def handler(message, response_type, params, context):
        return ElicitResult(action=answer)

    with pytest.raises(ToolError, match="not confirmed"):
        _write_via_client(handler, _writes_on(monkeypatch))
    assert fake.calls == []


def test_unticked_confirmation_box_is_a_no(fake, monkeypatch):
    from fastmcp.client.elicitation import ElicitResult

    async def handler(message, response_type, params, context):
        return ElicitResult(action="accept", content={"value": False})

    with pytest.raises(ToolError, match="not confirmed"):
        _write_via_client(handler, _writes_on(monkeypatch))
    assert fake.calls == []


def test_modern_protocol_has_no_back_channel_and_is_not_blocked(fake, monkeypatch, caplog):
    caplog.set_level(logging.INFO, logger="omada_mcp.audit")

    async def handler(message, response_type, params, context):
        raise AssertionError("cannot be asked on this protocol era")

    _write_via_client(handler, _writes_on(monkeypatch), mode="auto")
    assert len(fake.calls) == 1 and '"confirmation": "unsupported"' in caplog.text


def test_client_without_elicitation_is_not_blocked(fake, monkeypatch, caplog):
    caplog.set_level(logging.INFO, logger="omada_mcp.audit")
    _write_via_client(None, _writes_on(monkeypatch))
    assert len(fake.calls) == 1
    assert '"confirmation": "unsupported"' in caplog.text


def test_confirmation_can_be_turned_off(fake, monkeypatch, caplog):
    caplog.set_level(logging.INFO, logger="omada_mcp.audit")

    async def handler(message, response_type, params, context):
        raise AssertionError("must not ask")

    _write_via_client(handler, _writes_on(monkeypatch, confirm_writes=False))
    assert len(fake.calls) == 1 and '"confirmation": "disabled"' in caplog.text


# --- failed-auth limiter -------------------------------------------------------


def _asgi_status(app, host="10.0.0.1"):
    sent = []

    async def send(msg):
        sent.append(msg)

    async def receive():
        return {"type": "http.request"}

    asyncio.run(app({"type": "http", "client": (host, 1234)}, receive, send))
    return sent[0]["status"]


def test_limiter_blocks_after_n_failures_per_ip_and_expires():
    now = [0.0]

    async def app(scope, receive, send):
        await send({"type": "http.response.start", "status": 401, "headers": []})

    limiter = server.FailedAuthLimiter(app, max_failures=3, window=60, clock=lambda: now[0])
    assert [_asgi_status(limiter) for _ in range(3)] == [401, 401, 401]
    assert _asgi_status(limiter) == 429
    assert _asgi_status(limiter, host="10.0.0.2") == 401, "other clients are unaffected"
    now[0] = 61.0
    assert _asgi_status(limiter) == 401, "the window expires"


def test_limiter_ignores_successful_requests():
    async def ok(scope, receive, send):
        await send({"type": "http.response.start", "status": 200, "headers": []})

    limiter = server.FailedAuthLimiter(ok, max_failures=1)
    assert [_asgi_status(limiter) for _ in range(5)] == [200] * 5


def test_limiter_keys_on_the_peer_address_not_on_forwarding_headers():
    async def deny(scope, receive, send):
        await send({"type": "http.response.start", "status": 401, "headers": []})

    limiter = server.FailedAuthLimiter(deny, max_failures=1)
    sent = []

    async def send(msg):
        sent.append(msg["status"] if msg["type"] == "http.response.start" else None)

    async def receive():
        return {"type": "http.request"}

    for forged in (b"1.1.1.1", b"2.2.2.2"):  # rotating the header must not dodge the limit
        scope = {
            "type": "http",
            "client": ("10.0.0.9", 1),
            "headers": [(b"x-forwarded-for", forged)],
        }
        asyncio.run(limiter(scope, receive, send))
    assert [x for x in sent if x] == [401, 429]


def test_limiter_sweeps_stale_entries():
    now = [0.0]

    async def deny(scope, receive, send):
        await send({"type": "http.response.start", "status": 401, "headers": []})

    limiter = server.FailedAuthLimiter(deny, max_failures=5, window=60, clock=lambda: now[0])
    for i in range(1100):
        _asgi_status(limiter, host=f"10.1.{i // 250}.{i % 250}")
    now[0] = 120.0
    _asgi_status(limiter, host="10.9.9.9")
    assert len(limiter._failures) <= 2


def _http_status(
    cfg: server.Config, host: str, origin: str | None = None, local: str | None = None
) -> int:
    from starlette.testclient import TestClient

    app = server.build_server(cfg).http_app(**server.http_run_kwargs(cfg))
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
    hdr = {"Authorization": "Bearer " + "t" * 16, "Accept": "application/json, text/event-stream"}
    hdr |= {"Host": host} | ({"Origin": origin} if origin else {})
    # base_url sets the connection's local address (a LAN name, not loopback);
    # FastMCP always allows that address as a Host, so it differs from `host`.
    with TestClient(app, base_url="http://" + (local or host)) as c:
        return c.post("/mcp", json=body, headers=hdr).status_code


def test_http_bad_origin_gets_403_on_a_lan_bind() -> None:
    # Spec: a bad Origin MUST get 403. Without the explicit empty origin list
    # FastMCP's "auto" mode skips the check for non-loopback connections.
    cfg = server.Config(auth_token="t" * 16)
    assert _http_status(cfg, "omada-mcp.lan", "http://evil.example") == 403
    assert _http_status(cfg, "omada-mcp.lan") not in (403, 421)  # no Origin: tool clients


def test_http_host_allowlist_gets_421() -> None:
    cfg = server.Config(auth_token="t" * 16, allowed_hosts=("omada-mcp.lan",))
    assert _http_status(cfg, "evil.example", local="omada-mcp.lan") == 421
    assert _http_status(cfg, "omada-mcp.lan", "http://evil.example") == 403
    assert _http_status(cfg, "omada-mcp.lan") not in (403, 421)
