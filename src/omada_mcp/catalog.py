"""Operation catalog built from the Omada controller's own OpenAPI spec.

Loaded live from the controller at startup (or refreshed on demand) so the
catalog tracks whichever endpoints actually exist on *that* controller's
firmware. No per-endpoint code to fall out of sync as Omada API versions
add, remove, or deprecate operations - falls back to a bundled snapshot
(``openapi/controller-spec.json``) only if the controller can't be reached.
"""

from __future__ import annotations

import base64
import json
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import quote

import httpx

from omada_auth.auth import new_client

_DEV_SPEC_PATH = Path(__file__).resolve().parent.parent.parent / "openapi" / "controller-spec.json"
_METHODS = ("get", "post", "put", "delete", "patch")
_OMADAC_ID_PARAM = "omadacId"


# Omada uses POST for filtered/statistics queries, so the HTTP method alone
# would mislabel them as writes. Fail closed: a POST is a write unless its
# operationId starts with one of these verbs or is in the explicit list below.
# (Checked against the 581 POST operations of the bundled spec: all 80 get*,
# 19 check*, 2 verify* and 2 print* are reads. Other export* operations send
# email or schedule reports, so they stay writes.)
_READ_POST_PREFIXES = ("get", "check", "verify", "print")
# GETs fail closed too: the spec has state-changing GETs (stopPackageCapture,
# refreshDnsCacheListTemplate), so a GET is a read only if its id starts with
# one of these. firstCheckConnection and autoCreateSdWanGroupName stay writes.
_READ_GET_PREFIXES = _READ_POST_PREFIXES + (
    "query",
    "list",
    "count",
    "download",
    "export",
    "search",
    "obtain",
    "exist",
    "bound",
)
_READ_POST_IDS = frozenset(
    {
        "globalClientStatByDevice",
        "exportClient",
        "exportSiteDeviceList",
        "exportGlobalDeviceList",
        "exportLogListForGlobal",
        "exportAuditLogListForGlobal",
        "exportRogueApsGlobal",
        "downloadCaptureFile",
    }
)


def classify(method: str, operation_id: str) -> str:
    """ "read" or "write". Anything not provably a read is a write."""
    method = method.upper()
    if method == "GET" and operation_id.lower().startswith(_READ_GET_PREFIXES):
        return "read"
    if method == "POST" and (
        operation_id in _READ_POST_IDS or operation_id.lower().startswith(_READ_POST_PREFIXES)
    ):
        return "read"
    return "write"


@dataclass(frozen=True)
class Operation:
    operation_id: str
    method: str
    path: str  # full template, e.g. /openapi/v1/{omadacId}/sites/{siteId}/clients
    summary: str
    deprecated: bool
    parameters: list[dict[str, Any]]  # path/query params, omadacId excluded (auto-filled)
    request_body_schema: dict[str, Any] | None
    tags: tuple[str, ...] = ()
    access: str = "write"  # "read" or "write", see classify()
    body_content_type: str | None = None  # "application/json" or "multipart/form-data"


@dataclass
class Catalog:
    operations: dict[str, Operation]
    source: str  # "live" or "bundled:<path>"
    version: str | None
    # components.schemas of the spec, so get_schema() can expand a $ref that
    # the depth limit left unresolved.
    schemas: dict[str, Any] = field(default_factory=dict)


def _fetch_live_spec(base_url: str, verify_ssl: bool | str) -> dict[str, Any] | None:
    try:
        with new_client(base_url, verify_ssl, timeout=10.0) as client:
            resp = client.get("/v3/api-docs/00%20All")
        resp.raise_for_status()
        return resp.json()
    except (httpx.HTTPError, ValueError, OSError):
        # ValueError: reachable but non-JSON body (e.g. a misconfigured
        # OMADA_BASE_URL hitting an HTML page) - fall back same as unreachable.
        return None


def _bundled_spec_path() -> Path | None:
    """Locate the bundled spec snapshot.

    __file__-relative only resolves correctly for an editable/dev install
    (this repo's own src-layout); a non-editable install (e.g. the Docker
    image, per uv's recommended multi-stage build) puts this file under
    .venv/lib/.../site-packages instead, so also check cwd and an explicit
    override - whichever the deployment actually puts the file at.
    """
    candidates = [
        p
        for p in (
            os.environ.get("OMADA_MCP_SPEC_PATH"),
            "openapi/controller-spec.json",
            str(_DEV_SPEC_PATH),
        )
        if p
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.is_file():
            return path
    return None


def _load_bundled_spec() -> dict[str, Any] | None:
    path = _bundled_spec_path()
    if path is None:
        return None
    return json.loads(path.read_text())


def load_spec(base_url: str, verify_ssl: bool | str) -> tuple[dict[str, Any], str]:
    """Prefer the controller's own live spec; fall back to the bundled snapshot."""
    live = _fetch_live_spec(base_url, verify_ssl)
    if live is not None:
        return live, "live"
    bundled_path = _bundled_spec_path()
    bundled = _load_bundled_spec()
    if bundled is not None:
        print(
            f"warning: could not reach {base_url} for a live spec; "
            f"using bundled snapshot {bundled_path}",
            file=sys.stderr,
        )
        return bundled, f"bundled:{bundled_path}"
    raise RuntimeError(
        f"no OpenAPI spec available: controller at {base_url} unreachable "
        f"and no bundled snapshot found (set OMADA_MCP_SPEC_PATH, or run from the repo root)"
    )


def _resolve_ref(spec: dict[str, Any], ref: str) -> dict[str, Any]:
    node: Any = spec
    try:
        for part in ref.lstrip("#/").split("/"):
            node = node[part]
    except (KeyError, TypeError):
        return {"$ref": ref, "note": "unresolvable reference, not expanded"}
    return node


def _resolve_schema(
    spec: dict[str, Any], schema: Any, depth: int = 4, _seen: frozenset[str] = frozenset()
) -> Any:
    """Dereference $ref for a self-contained schema, with cycle/depth guards."""
    if not isinstance(schema, dict):
        return schema
    if depth <= 0:
        if "$ref" in schema:
            ref = schema["$ref"]
            return {
                "$ref": ref,
                "note": f"not expanded (depth limit), call get_schema('{ref.rsplit('/', 1)[-1]}')",
            }
        return schema
    if "$ref" in schema:
        ref = schema["$ref"]
        if ref in _seen:
            return {"$ref": ref, "note": "circular or too-deep reference, not expanded further"}
        return _resolve_schema(spec, _resolve_ref(spec, ref), depth - 1, _seen | {ref})
    resolved = dict(schema)
    # Map-typed schemas (dict-valued additionalProperties) aren't walked -
    # none exist in the bundled spec today, add if a future firmware uses one.
    if "properties" in resolved:
        resolved["properties"] = {
            k: _resolve_schema(spec, v, depth - 1, _seen) for k, v in resolved["properties"].items()
        }
    if "items" in resolved:
        resolved["items"] = _resolve_schema(spec, resolved["items"], depth - 1, _seen)
    for key in ("allOf", "oneOf", "anyOf"):
        if key in resolved:
            resolved[key] = [_resolve_schema(spec, s, depth - 1, _seen) for s in resolved[key]]
    return resolved


def build_catalog(
    spec: dict[str, Any], source: str, *, include_deprecated: bool = False
) -> Catalog:
    """Index every {omadacId}-scoped operation in the spec by operationId.

    Excludes MSP (``{mspId}``-scoped, multi-tenant reseller) paths: this
    server authenticates as a single-site client-credentials app, which
    can't resolve an mspId scope - not a size trim, an auth-scope limit.
    Excludes deprecated operations by default (``include_deprecated=True``
    to keep them).
    """
    operations: dict[str, Operation] = {}
    for path, item in spec.get("paths", {}).items():
        if f"{{{_OMADAC_ID_PARAM}}}" not in path:
            continue
        for method, op in item.items():
            if method not in _METHODS or not isinstance(op, dict):
                continue
            if op.get("deprecated") and not include_deprecated:
                continue
            operation_id = op.get("operationId")
            if not operation_id:
                continue
            params = [
                {
                    "name": p["name"],
                    "in": p["in"],
                    "required": p.get("required", False),
                    "schema": _resolve_schema(spec, p.get("schema", {})),
                }
                for p in op.get("parameters", [])
                if p["name"] != _OMADAC_ID_PARAM
            ]
            body_schema = None
            body_type = None
            content = op.get("requestBody", {}).get("content", {})
            for body_type in ("application/json", "multipart/form-data"):
                body = content.get(body_type, {}).get("schema")
                if body:
                    body_schema = _resolve_schema(spec, body)
                    break
            else:
                body_type = None
            operations[operation_id] = Operation(
                operation_id=operation_id,
                method=method.upper(),
                path=path,
                summary=op.get("summary", ""),
                deprecated=bool(op.get("deprecated")),
                parameters=params,
                request_body_schema=body_schema,
                tags=tuple(op.get("tags") or ()),
                access=classify(method, operation_id),
                body_content_type=body_type,
            )
    version = spec.get("info", {}).get("version")
    schemas = spec.get("components", {}).get("schemas", {})
    return Catalog(operations=operations, source=source, version=version, schemas=schemas)


def get_schema(catalog: Catalog, name: str, depth: int = 4) -> Any:
    """Expand one named component schema, for a $ref that get_operation_schema left folded."""
    name = name.rsplit("/", 1)[-1]
    if name not in catalog.schemas:
        raise ValueError(f"unknown schema {name!r}")
    spec = {"components": {"schemas": catalog.schemas}}
    return _resolve_schema(spec, {"$ref": f"#/components/schemas/{name}"}, depth)


def search(catalog: Catalog, query: str, limit: int = 20) -> list[dict[str, Any]]:
    """Case-insensitive search: every whitespace-separated word must appear in
    the operationId, summary, path or tags (so "wlan ssid" and "block client" work)."""
    tokens = query.lower().split()
    if not tokens:
        return []
    hits = []
    for op in catalog.operations.values():
        hay = f"{op.operation_id} {op.summary} {op.path} {' '.join(op.tags)}".lower()
        if all(t in hay for t in tokens):
            # Rank: operationId starts with the first word, then more words in
            # the id/summary (not just the path), then shorter paths.
            head = f"{op.operation_id} {op.summary}".lower()
            hits.append(
                (
                    not op.operation_id.lower().startswith(tokens[0]),
                    -sum(t in head for t in tokens),
                    len(op.path),
                    op.operation_id,
                    op,
                )
            )
    hits.sort(key=lambda h: h[:4])
    return [
        {
            "operation_id": o.operation_id,
            "method": o.method,
            "access": o.access,
            "path": o.path,
            "summary": o.summary,
        }
        for *_, o in hits[:limit]
    ]


def build_request_path(op: Operation, omadac_id: str, path_params: dict[str, Any]) -> str:
    """Substitute {omadacId} (auto) and caller-supplied {name} path params into op.path.

    Each value is percent-encoded with no "safe" characters, so a value
    like "../../msp/1/sites" can't escape this operation's own path
    template (a "/" in a path param becomes "%2F", a single opaque path
    segment, not an extra separator). A bare "." or ".." is rejected
    outright because percent-encoding does not change it.
    """
    # omadacId always comes from the session: a caller-supplied one (an agent
    # passing "" or a guessed id) must not override it.
    values = {**path_params, _OMADAC_ID_PARAM: omadac_id}
    required_path_params = {p["name"] for p in op.parameters if p["in"] == "path"}
    missing = required_path_params - values.keys()
    if missing:
        raise ValueError(f"{op.operation_id} missing required path_params: {sorted(missing)}")
    for k, v in values.items():
        # quote() leaves "." alone, and httpx collapses "/../" segments.
        if str(v) in (".", "..") or "\x00" in str(v):
            raise ValueError(f"{op.operation_id}: invalid path param {k!r}")
    encoded = {k: quote(str(v), safe="") for k, v in values.items()}
    try:
        return op.path.format(**encoded)
    except KeyError as e:
        raise ValueError(f"{op.operation_id} references unknown path param {e}") from None


def build_call_kwargs(
    query_params: dict[str, Any] | None,
    body: Any = None,
    files: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """httpx kwargs for a dispatched call.

    body uses an ``is not None`` check (not truthy) so ``body={}`` - a
    real, meaningful "send an empty JSON object" - still gets sent;
    query_params uses a truthy check so an empty/absent query string
    doesn't add a stray ``params=``. ``files`` maps a multipart field name
    to ``{"filename", "content_base64", "content_type"?}``; with files, a dict
    ``body`` supplies the other parts of the same multipart request.
    """
    kwargs: dict[str, Any] = {}
    if query_params:
        kwargs["params"] = query_params
    if files:
        try:
            kwargs["files"] = {
                field: (
                    f["filename"],
                    base64.b64decode(f["content_base64"], validate=True),
                    f.get("content_type", "application/octet-stream"),
                )
                for field, f in files.items()
            }
        except (KeyError, TypeError, ValueError) as e:
            raise ValueError(
                "files must map field -> {filename, content_base64, content_type?} "
                f"with valid base64 ({type(e).__name__})"
            ) from None
        if isinstance(body, dict):
            # Object-valued parts (e.g. the "config" of createGoogleLdapProfile)
            # are sent as application/json parts, which is what a Spring
            # @RequestPart expects. Plain string values are ordinary form fields.
            kwargs["data"] = {k: v for k, v in body.items() if isinstance(v, str)}
            for k, v in body.items():
                if not isinstance(v, str):
                    kwargs["files"][k] = (None, json.dumps(v), "application/json")
    elif body is not None:
        kwargs["json"] = body
    return kwargs
