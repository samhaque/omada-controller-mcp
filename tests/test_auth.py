"""Self-check for the auth shim, no live controller required.

Run: uv run pytest tests/test_auth.py
"""

from __future__ import annotations

import os
import tempfile
import threading
from pathlib import Path

import httpx
import pytest

from omada_auth.auth import OmadaSession, _env_or_file

FAKE_OMADAC_ID = "0123456789abcdef0123456789abcdef"
FAKE_TOKEN = "AT-fake-token"


def _fake_handler(request: httpx.Request) -> httpx.Response:
    if request.url.path == "/api/info":
        return httpx.Response(
            200, json={"errorCode": 0, "msg": "Success.", "result": {"omadacId": FAKE_OMADAC_ID}}
        )
    if request.url.path == "/openapi/authorize/token":
        assert request.url.params["grant_type"] == "client_credentials"
        return httpx.Response(
            200,
            json={
                "errorCode": 0,
                "msg": "Open API Get Access Token successfully.",
                "result": {"accessToken": FAKE_TOKEN, "tokenType": "bearer", "expiresIn": 7200},
            },
        )
    if request.url.path == "/openapi/v1/OC/sites":
        assert request.headers["Authorization"] == f"AccessToken={FAKE_TOKEN}"
        return httpx.Response(
            200, json={"errorCode": 0, "msg": "Success.", "result": {"siteList": []}}
        )
    if request.url.path == "/openapi/v1/OC/fail":
        return httpx.Response(200, json={"errorCode": -1, "msg": "boom", "result": None})
    if request.url.path == "/openapi/v1/OC/bad-request":
        return httpx.Response(400, json={"errorCode": -1001, "msg": "Invalid request parameters."})
    if request.url.path == "/openapi/v1/OC/html":
        return httpx.Response(
            502, text="<html>bad gateway</html>", headers={"content-type": "text/html"}
        )
    raise AssertionError(f"unexpected request: {request.url}")


def _session() -> OmadaSession:
    session = OmadaSession.__new__(OmadaSession)
    session.base_url = "https://controller.test"
    session.verify_ssl = True
    session.client_id = "id"
    session.client_secret = "secret"
    session._omadac_id = None
    session._token = None
    session._token_expires_at = 0.0
    session._lock = threading.Lock()
    session._raw_client = lambda: httpx.Client(  # type: ignore[method-assign]
        base_url=session.base_url, transport=httpx.MockTransport(_fake_handler)
    )
    return session


def test_omadac_id_and_token():
    session = _session()
    assert session.omadac_id == FAKE_OMADAC_ID
    assert session.token == FAKE_TOKEN
    # cached, no re-fetch needed within expiry window
    assert session.token == FAKE_TOKEN


def test_authenticated_client_header():
    session = _session()
    client = session.client()
    assert client._base_url == "https://controller.test"
    headers = client.get_httpx_client().headers
    assert headers["Authorization"] == f"AccessToken={FAKE_TOKEN}"


def test_request_returns_result_and_raises_on_error_code():
    session = _session()
    result = session.request("GET", "/openapi/v1/OC/sites")
    assert result == {"siteList": []}

    with pytest.raises(RuntimeError, match="boom"):
        session.request("GET", "/openapi/v1/OC/fail")


def test_request_surfaces_controller_msg_on_http_error():
    session = _session()
    with pytest.raises(RuntimeError, match=r"-1001 \(HTTP 400\).*Invalid request parameters"):
        session.request("GET", "/openapi/v1/OC/bad-request")
    with pytest.raises(RuntimeError, match="HTTP 502, non-JSON body: bad gateway") as exc:
        session.request("GET", "/openapi/v1/OC/html")
    assert FAKE_TOKEN not in str(exc.value)


def test_env_or_file_prefers_direct_env_var():
    os.environ["OMADA_TEST_SECRET"] = "direct-value"
    try:
        assert _env_or_file("OMADA_TEST_SECRET") == "direct-value"
    finally:
        del os.environ["OMADA_TEST_SECRET"]


def test_env_or_file_reads_file_when_direct_var_unset():
    os.environ.pop("OMADA_TEST_SECRET", None)
    with tempfile.TemporaryDirectory() as tmp:
        secret_path = Path(tmp) / "secret"
        secret_path.write_text("from-file-value\n")
        os.environ["OMADA_TEST_SECRET_FILE"] = str(secret_path)
        try:
            assert _env_or_file("OMADA_TEST_SECRET") == "from-file-value"
        finally:
            del os.environ["OMADA_TEST_SECRET_FILE"]


def test_session_reads_credentials_from_file_env_vars():
    with tempfile.TemporaryDirectory() as tmp:
        id_path = Path(tmp) / "client_id"
        secret_path = Path(tmp) / "client_secret"
        id_path.write_text("id-from-file\n")
        secret_path.write_text("secret-from-file\n")
        env_backup = {k: os.environ.get(k) for k in ("OMADA_CLIENT_ID", "OMADA_CLIENT_SECRET")}
        os.environ.pop("OMADA_CLIENT_ID", None)
        os.environ.pop("OMADA_CLIENT_SECRET", None)
        os.environ["OMADA_CLIENT_ID_FILE"] = str(id_path)
        os.environ["OMADA_CLIENT_SECRET_FILE"] = str(secret_path)
        try:
            session = OmadaSession(base_url="https://controller.test")
            assert session.client_id == "id-from-file"
            assert session.client_secret == "secret-from-file"
        finally:
            del os.environ["OMADA_CLIENT_ID_FILE"]
            del os.environ["OMADA_CLIENT_SECRET_FILE"]
            for k, v in env_backup.items():
                if v is not None:
                    os.environ[k] = v


# --- token handling ----------------------------------------------------------


def _counting_session(handler):
    session = _session()
    session._raw_client = lambda: httpx.Client(  # type: ignore[method-assign]
        base_url=session.base_url, transport=httpx.MockTransport(handler)
    )
    return session


def test_expired_token_is_replaced_and_the_call_replayed_once():
    fetches, seen = [], []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/info":
            return httpx.Response(200, json={"errorCode": 0, "result": {"omadacId": "OC"}})
        if request.url.path == "/openapi/authorize/token":
            fetches.append(1)
            token = f"AT-{len(fetches)}"
            return httpx.Response(
                200, json={"errorCode": 0, "result": {"accessToken": token, "expiresIn": 7200}}
            )
        seen.append(request.headers["Authorization"])
        if request.headers["Authorization"] == "AccessToken=AT-1":
            return httpx.Response(200, json={"errorCode": -44112, "msg": "token expired"})
        return httpx.Response(200, json={"errorCode": 0, "result": {"ok": 1}})

    session = _counting_session(handler)
    assert session.request("GET", "/openapi/v1/OC/sites") == {"ok": 1}
    assert seen == ["AccessToken=AT-1", "AccessToken=AT-2"] and len(fetches) == 2


def test_token_rejected_twice_raises_instead_of_looping():
    fetches = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/info":
            return httpx.Response(200, json={"errorCode": 0, "result": {"omadacId": "OC"}})
        if request.url.path == "/openapi/authorize/token":
            fetches.append(1)
            return httpx.Response(
                200, json={"errorCode": 0, "result": {"accessToken": "AT", "expiresIn": 7200}}
            )
        return httpx.Response(200, json={"errorCode": -44113, "msg": "token invalid"})

    session = _counting_session(handler)
    with pytest.raises(RuntimeError, match="-44113"):
        session.request("GET", "/openapi/v1/OC/sites")
    assert len(fetches) == 2


def test_concurrent_callers_share_one_token_fetch():
    fetches = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/info":
            return httpx.Response(200, json={"errorCode": 0, "result": {"omadacId": "OC"}})
        fetches.append(1)
        return httpx.Response(
            200, json={"errorCode": 0, "result": {"accessToken": "AT", "expiresIn": 7200}}
        )

    session = _counting_session(handler)
    session.omadac_id  # noqa: B018, resolve once up front
    threads = [threading.Thread(target=lambda: session.token) for _ in range(16)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert len(fetches) == 1


def test_non_json_success_is_summarized_not_dumped():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/info":
            return httpx.Response(200, json={"errorCode": 0, "result": {"omadacId": "OC"}})
        if request.url.path == "/openapi/authorize/token":
            return httpx.Response(
                200, json={"errorCode": 0, "result": {"accessToken": "AT", "expiresIn": 7200}}
            )
        if request.url.path.endswith("/csv"):
            return httpx.Response(200, text="a,b\n" * 10_000, headers={"content-type": "text/csv"})
        if request.url.path.endswith("/xlsx"):
            xlsx = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;charset=utf-8"
            return httpx.Response(200, content=b"PK\x03\x04", headers={"content-type": xlsx})
        if request.url.path.endswith("/small"):
            return httpx.Response(
                200, content=b"\x00\x01", headers={"content-type": "application/zip"}
            )
        return httpx.Response(
            200, content=b"\x00" * 100_000, headers={"content-type": "application/zip"}
        )

    session = _counting_session(handler)
    csv = session.request("GET", "/x/csv")
    assert csv["size"] == 40_000 and len(csv["text"]) == 20_000 and csv["truncated"] is True
    assert session.request("GET", "/x/small")["base64"] == "AAE="
    xlsx = session.request("GET", "/x/xlsx")  # "xml" appears in its media type, it is binary
    assert "text" not in xlsx and xlsx["base64"] == "UEsDBA=="
    big = session.request("GET", "/x/big")
    assert "base64" not in big and "not returned" in big["note"]


def test_new_client_builds_for_each_verify_mode():
    from omada_auth.auth import new_client

    for verify in (True, False):
        with new_client("https://controller.test:8043", verify) as client:
            assert str(client.base_url).startswith("https://controller.test")
    with pytest.raises(OSError):
        new_client("https://controller.test", "/no/such/ca.pem")


# --- transport options ----------------------------------------------------------


def _opts(monkeypatch, url, *, ipv4=True, proxies=None, bypass=False, verify=False):
    import socket
    import urllib.request

    from omada_auth import auth

    def fake_getaddrinfo(host, port, family=0, *a, **k):
        if family == socket.AF_INET and not ipv4:
            raise socket.gaierror
        return [(family, 0, 0, "", ("192.0.2.1", 0))]

    auth._ipv4_hosts.clear()
    monkeypatch.setattr(socket, "getaddrinfo", fake_getaddrinfo)
    monkeypatch.setattr(urllib.request, "getproxies", lambda: proxies or {})
    monkeypatch.setattr(urllib.request, "proxy_bypass", lambda host: bypass)
    return auth.transport_kwargs(url, verify)


def test_transport_forces_ipv4_only_when_the_host_has_one(monkeypatch):
    assert _opts(monkeypatch, "https://omada.local:8043")["local_address"] == "0.0.0.0"
    assert "local_address" not in _opts(monkeypatch, "https://omada.local:8043", ipv4=False)
    assert "local_address" not in _opts(monkeypatch, "https://[fe80::1]:8043")


def test_transport_honors_proxy_env_and_no_proxy(monkeypatch):
    proxies = {"https": "http://proxy.test:3128"}
    assert _opts(monkeypatch, "https://omada.local", proxies=proxies)["proxy"] == proxies["https"]
    assert "proxy" not in _opts(monkeypatch, "https://omada.local", proxies=proxies, bypass=True)
    assert "proxy" not in _opts(monkeypatch, "https://omada.local")


def test_transport_passes_verify_through(monkeypatch, tmp_path):
    import ssl

    assert _opts(monkeypatch, "https://o.local", verify=True)["verify"] is True
    assert _opts(monkeypatch, "https://o.local", verify=False)["verify"] is False
    # a CA bundle path becomes an SSLContext (and is cached, not reloaded per request)
    import certifi

    pem = tmp_path / "ca.pem"
    pem.write_text(Path(certifi.where()).read_text())
    ctx = _opts(monkeypatch, "https://o.local", verify=str(pem))["verify"]
    assert isinstance(ctx, ssl.SSLContext)
    assert _opts(monkeypatch, "https://o.local", verify=str(pem))["verify"] is ctx


# --- env file --------------------------------------------------------------------


def test_env_file_with_loose_permissions_is_ignored(monkeypatch, tmp_path, capsys):
    from omada_auth.auth import load_env_file

    env = tmp_path / ".omada.env"
    env.write_text("OMADA_CLIENT_ID=from-file\n")
    env.chmod(0o644)
    monkeypatch.setattr(os, "environ", {})
    load_env_file(env)
    assert "OMADA_CLIENT_ID" not in os.environ
    assert "chmod 600" in capsys.readouterr().err
    env.chmod(0o600)
    load_env_file(env)
    assert os.environ["OMADA_CLIENT_ID"] == "from-file"
