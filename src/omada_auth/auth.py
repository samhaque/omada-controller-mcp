"""Auth shim for the Omada Open API.

The generated SDK's spec has no securitySchemes. Omada uses a custom
``Authorization: AccessToken=<token>`` header, wired here by hand.
"""

from __future__ import annotations

import base64
import functools
import os
import re
import socket
import ssl
import sys
import threading
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import httpx

from omada_client.client import AuthenticatedClient, Client

DEFAULT_ENV_FILE = Path.home() / ".omada.env"
TOKEN_SAFETY_MARGIN_SECONDS = 60
# Controller errorCodes meaning "this access token is no longer valid" (expired,
# or revoked by a controller restart). The request was rejected before it ran,
# so fetching a fresh token and replaying it once is safe.
TOKEN_ERROR_CODES = frozenset({-44112, -44113})  # access token expired / invalid
# Non-JSON 2xx bodies (exports, backups) are summarized, not dumped into the
# agent's context: a text preview, and base64 only for small payloads.
TEXT_PREVIEW_CHARS = 20_000
BINARY_INLINE_MAX_BYTES = 32 * 1024


@functools.lru_cache(maxsize=4)
def _ca_context(cafile: str) -> ssl.SSLContext:
    return ssl.create_default_context(cafile=cafile)


_ipv4_hosts: set[str] = set()


def _has_ipv4(host: str) -> bool:
    # Only successes are cached: a failure may be a controller that is briefly
    # unreachable, and should be looked up again.
    if host in _ipv4_hosts:
        return True
    try:
        socket.getaddrinfo(host, None, socket.AF_INET)
    except socket.gaierror:
        return False
    _ipv4_hosts.add(host)
    return True


def transport_kwargs(base_url: str, verify: bool | str) -> dict[str, Any]:
    """HTTPTransport options for talking to the controller.

    IPv4: mDNS hosts (``*.local``) often also advertise a link-local IPv6
    address that httpx (no happy-eyeballs fallback, unlike curl) picks first
    and fails to route to. Binding the local side to 0.0.0.0 forces IPv4 while
    the hostname stays in the URL, so ``verify=True`` or a CA bundle still
    matches the certificate. Only done when the host has an IPv4 address: a
    literal IPv6 URL or an IPv6-only host keeps the default behavior.

    Proxy: a custom transport makes httpx ignore HTTP(S)_PROXY, so the stdlib
    lookup (env vars, plus NO_PROXY via proxy_bypass) is applied by hand.

    TLS: httpx ignores a Client's ``verify`` when a transport is given, so
    ``verify`` goes on the transport (a CA bundle path becomes an SSLContext).
    """
    host = urlsplit(base_url).hostname or ""
    kwargs: dict[str, Any] = {"verify": _ca_context(verify) if isinstance(verify, str) else verify}
    if host and not host.startswith("[") and ":" not in host and _has_ipv4(host):
        kwargs["local_address"] = "0.0.0.0"
    scheme = urlsplit(base_url).scheme
    proxy = urllib.request.getproxies().get(scheme)
    if proxy and host and not urllib.request.proxy_bypass(host):
        kwargs["proxy"] = proxy
    return kwargs


def new_client(base_url: str, verify: bool | str, timeout: float = 15.0) -> httpx.Client:
    """httpx client for the controller, see transport_kwargs for what it sets up."""
    transport = httpx.HTTPTransport(**transport_kwargs(base_url, verify))
    return httpx.Client(base_url=base_url, transport=transport, timeout=timeout)


def _env_or_file(name: str) -> str:
    """Read NAME from the environment, or from the file at NAME_FILE (Docker/K8s secrets)."""
    value = os.environ.get(name)
    if value:
        return value
    path = os.environ.get(f"{name}_FILE")
    if path:
        return Path(path).read_text().strip()
    return ""


def load_env_file(path: Path) -> None:
    """Populate os.environ from a KEY=VALUE env file, without overwriting existing vars.

    Like ssh with a private key, a file that group or other can read is
    refused (it holds client credentials), and only OMADA_* keys are taken so
    the file cannot inject PATH, PYTHONPATH or similar into the process.
    """
    if not path.is_file():
        return
    if path.stat().st_mode & 0o077:
        print(
            f"warning: ignoring {path}: readable by group/other "
            f"(mode {oct(path.stat().st_mode)[-3:]}); fix with: chmod 600 {path}",
            file=sys.stderr,
        )
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        if key.startswith("OMADA_"):
            os.environ.setdefault(key, value.strip().strip("\"'"))


def _error_snippet(resp: httpx.Response) -> str:
    """Short text of a non-JSON error page, e.g. Spring's "Required part 'data' is not present".

    The controller's framework errors (400, 415) carry the only hint of what
    was malformed. Text content types only, whitespace collapsed, tags dropped.
    """
    if not resp.headers.get("content-type", "").startswith("text/"):
        return ""
    text = " ".join(re.sub(r"<[^>]+>", " ", resp.text).split())[:200]
    return f": {text}" if text else ""


def _summarize_raw(resp: httpx.Response) -> dict[str, Any]:
    """Describe a non-JSON 2xx body without flooding the caller with it.

    A controller backup or config export can hold secrets and megabytes, so by
    default only the content type, size and a capped text preview come back.
    Base64 is included only for small binary bodies.
    """
    content = resp.content
    ctype = resp.headers.get("content-type", "")
    out: dict[str, Any] = {
        "contentType": ctype,
        "size": len(content),
        "contentDisposition": resp.headers.get("content-disposition"),
    }
    media = ctype.split(";")[0].strip().lower()
    if (
        media.startswith("text/")
        or media in ("application/xml", "application/csv")
        or media.endswith("+xml")
    ):
        text = content.decode("utf-8", errors="replace")
        out["text"] = text[:TEXT_PREVIEW_CHARS]
        out["truncated"] = len(text) > TEXT_PREVIEW_CHARS
    elif len(content) <= BINARY_INLINE_MAX_BYTES:
        out["base64"] = base64.b64encode(content).decode()
    else:
        out["note"] = f"binary body over {BINARY_INLINE_MAX_BYTES} bytes not returned"
    return out


@dataclass
class OmadaSession:
    """Holds a live, auto-refreshing Omada Open API session.

    Credentials are read from OMADA_CLIENT_ID / OMADA_CLIENT_SECRET (env, or
    ~/.omada.env as a fallback). repr=False on the secret/token fields only
    suppresses repr()/print() - it does not cover vars(), dataclasses.asdict(),
    or pickling, so don't dump session state through those either.
    """

    base_url: str = "https://your-controller.local:8043"
    # False for a self-signed LAN cert (the common case), True for a cert the
    # system trusts, or a path to a CA bundle file (OMADA_CA_BUNDLE) to trust
    # the controller's own cert with verification on.
    verify_ssl: bool | str = False
    client_id: str = field(default="", repr=False)
    client_secret: str = field(default="", repr=False)
    _omadac_id: str | None = field(default=None, init=False, repr=False)
    _token: str | None = field(default=None, init=False, repr=False)
    _token_expires_at: float = field(default=0.0, init=False, repr=False)
    # Tools run in worker threads, so token fetches must not interleave.
    _lock: threading.Lock = field(default_factory=threading.Lock, init=False, repr=False)

    def __post_init__(self) -> None:
        # Explicit env / secret-file injection outranks the personal
        # ~/.omada.env fallback, so a Docker/K8s-mounted secret always wins
        # over a stale dotfile if both happen to be present.
        self.client_id = self.client_id or _env_or_file("OMADA_CLIENT_ID")
        self.client_secret = self.client_secret or _env_or_file("OMADA_CLIENT_SECRET")
        if not self.client_id or not self.client_secret:
            load_env_file(DEFAULT_ENV_FILE)
            self.client_id = self.client_id or _env_or_file("OMADA_CLIENT_ID")
            self.client_secret = self.client_secret or _env_or_file("OMADA_CLIENT_SECRET")
        if not self.client_id or not self.client_secret:
            raise RuntimeError(
                "OMADA_CLIENT_ID / OMADA_CLIENT_SECRET not set "
                "(env, OMADA_CLIENT_ID_FILE/OMADA_CLIENT_SECRET_FILE, or ~/.omada.env)"
            )

    def _raw_client(self) -> httpx.Client:
        return new_client(self.base_url, self.verify_ssl)

    @property
    def omadac_id(self) -> str:
        if self._omadac_id is None:
            try:
                with self._raw_client() as c:
                    resp = c.get("/api/info")
                    resp.raise_for_status()
                    body = resp.json()
            except (httpx.HTTPError, ValueError) as e:
                # ValueError covers resp.json() on a non-JSON (e.g. HTML) body -
                # a reachable-but-misconfigured OMADA_BASE_URL shouldn't crash
                # with a raw traceback.
                raise RuntimeError(f"GET /api/info failed: {type(e).__name__}") from None
            if body.get("errorCode") != 0:
                raise RuntimeError(f"GET /api/info failed: errorCode={body.get('errorCode')}")
            self._omadac_id = body["result"]["omadacId"]
        return self._omadac_id

    def _fetch_token(self) -> None:
        # Any httpx exception here carries the raw request, whose body has
        # client_secret in plaintext (e.g. exc.request.content) - never let
        # one escape this function, so a caller logging the exception can't
        # accidentally print the secret.
        try:
            with self._raw_client() as c:
                resp = c.post(
                    "/openapi/authorize/token",
                    params={"grant_type": "client_credentials"},
                    json={
                        "omadacId": self.omadac_id,
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                    },
                )
                resp.raise_for_status()
                body = resp.json()
        except (httpx.HTTPError, ValueError) as e:
            raise RuntimeError(f"token request failed: {type(e).__name__}") from None
        if body.get("errorCode") != 0:
            raise RuntimeError(
                f"token request failed: errorCode={body.get('errorCode')} msg={body.get('msg')}"
            )
        result = body["result"]
        self._token = result["accessToken"]
        self._token_expires_at = (
            time.monotonic() + result["expiresIn"] - TOKEN_SAFETY_MARGIN_SECONDS
        )

    @property
    def token(self) -> str:
        with self._lock:
            if self._token is None or time.monotonic() >= self._token_expires_at:
                self._fetch_token()
            assert self._token is not None
            return self._token

    def _invalidate_token(self, rejected: str) -> None:
        # Only drop it if it is still the rejected one: another thread may
        # already have fetched a replacement.
        with self._lock:
            if self._token == rejected:
                self._token = None

    def request(self, method: str, path: str, **kwargs: Any) -> Any:
        """Authenticated call to an absolute controller path, e.g.
        ``/openapi/v1/<omadacId>/sites`` (v1 and v2 both fine - the caller
        supplies the full path, already substituted).

        For callers (the MCP server's dynamic operation dispatch, ad hoc
        scripts) that don't need a full generated-SDK operation module.
        Returns the parsed ``result`` field; raises RuntimeError on a
        non-zero ``errorCode`` or a non-2xx response. A 2xx non-JSON body
        (an export or backup) returns a summary dict, see ``_summarize_raw``.
        A token the controller rejects is replaced and the call replayed once.
        """
        for attempt in (1, 2):
            token = self.token
            resp = self._send(method, path, token, kwargs)
            try:
                body = resp.json()
            except ValueError:
                body = None
            rejected = isinstance(body, dict) and body.get("errorCode") in TOKEN_ERROR_CODES
            if rejected and attempt == 1:
                self._invalidate_token(token)
                continue
            break
        if not isinstance(body, dict):
            if resp.is_success:
                return _summarize_raw(resp)
            raise RuntimeError(
                f"request to {path} failed: HTTP {resp.status_code}, non-JSON body"
                f"{_error_snippet(resp)}"
            )
        # A 4xx from the controller still carries a JSON errorCode/msg that
        # says what was wrong (e.g. a missing required query param). Surface
        # it instead of a bare HTTPStatusError, so an agent can fix its call.
        if resp.is_error or body.get("errorCode") != 0:
            msg = body.get("msg") or body.get("message") or body.get("error")
            raise RuntimeError(
                f"Omada API error {body.get('errorCode')} (HTTP {resp.status_code}) "
                f"on {path}: {msg}"
            )
        return body.get("result")

    def _send(self, method: str, path: str, token: str, kwargs: dict[str, Any]) -> httpx.Response:
        # An uncaught httpx exception here carries the request, whose headers
        # hold the live access token - never let one escape this function.
        try:
            with self._raw_client() as c:
                return c.request(
                    method, path, headers={"Authorization": f"AccessToken={token}"}, **kwargs
                )
        except httpx.HTTPError as e:
            raise RuntimeError(f"request to {path} failed: {type(e).__name__}") from None

    def client(self) -> AuthenticatedClient:
        """An AuthenticatedClient for generated API calls.

        Generated operations take ``omadac_id`` as an explicit path
        parameter (every spec path embeds ``{omadacId}``), so base_url stays
        the bare controller URL rather than pre-baking the id into it.
        """
        return AuthenticatedClient(
            base_url=self.base_url,
            token=f"AccessToken={self.token}",
            prefix="",
            verify_ssl=self.verify_ssl,
        )

    def unauthenticated_client(self) -> Client:
        return Client(base_url=self.base_url, verify_ssl=self.verify_ssl)
