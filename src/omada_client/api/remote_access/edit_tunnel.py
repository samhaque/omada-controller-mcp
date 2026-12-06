from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.nat_traversal_tunnel_modify_open_api_vo import (
    NatTraversalTunnelModifyOpenApiVO,
)
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    tunnel_id: str,
    *,
    body: NatTraversalTunnelModifyOpenApiVO,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/remoteAccess/tunnel/{tunnel_id}".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            tunnel_id=quote(str(tunnel_id), safe=""),
        ),
    }

    _kwargs["json"] = body.to_dict()

    headers["Content-Type"] = "application/json"

    _kwargs["headers"] = headers
    return _kwargs


def _parse_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Any | None:
    if client.raise_on_unexpected_status:
        raise errors.UnexpectedStatus(response.status_code, response.content)
    else:
        return None


def _build_response(
    *, client: AuthenticatedClient | Client, response: httpx2.Response
) -> Response[Any]:
    return Response(
        status_code=HTTPStatus(response.status_code),
        content=response.content,
        headers=response.headers,
        parsed=_parse_response(client=client, response=response),
    )


def sync_detailed(
    omadac_id: str,
    site_id: str,
    tunnel_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: NatTraversalTunnelModifyOpenApiVO,
) -> Response[Any]:
    """Modify remote access tunnel information

     Modify remote access tunnel information<br/><br/>The interface requires one of the permissions:
    <br/>Site Tools Manager Modify<br/>Site Tools Manager Modify

    Args:
        omadac_id (str):
        site_id (str):
        tunnel_id (str):
        body (NatTraversalTunnelModifyOpenApiVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        tunnel_id=tunnel_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_id: str,
    tunnel_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: NatTraversalTunnelModifyOpenApiVO,
) -> Response[Any]:
    """Modify remote access tunnel information

     Modify remote access tunnel information<br/><br/>The interface requires one of the permissions:
    <br/>Site Tools Manager Modify<br/>Site Tools Manager Modify

    Args:
        omadac_id (str):
        site_id (str):
        tunnel_id (str):
        body (NatTraversalTunnelModifyOpenApiVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        tunnel_id=tunnel_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
