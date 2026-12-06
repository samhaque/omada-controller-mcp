from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.create_group_open_api_vo import CreateGroupOpenApiVO
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_template_id: str,
    group_type: str,
    group_id: str,
    *,
    body: CreateGroupOpenApiVO,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/openapi/v1/{omadac_id}/sitetemplates/{site_template_id}/profiles/groups/{group_type}/{group_id}".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_template_id=quote(str(site_template_id), safe=""),
            group_type=quote(str(group_type), safe=""),
            group_id=quote(str(group_id), safe=""),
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
    site_template_id: str,
    group_type: str,
    group_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: CreateGroupOpenApiVO,
) -> Response[Any]:
    """Modify an exist group profile template

     Modify an exist group profile template with the given params.<br/><br/>The interface requires one of
    the permissions: <br/>Global Site Template Manager Modify<br/><br/>The possible error code for the
    interface in the returned body is one of the following error codes (non generic error codes):
    <br/>-33009  -  This site template does not exist.<br/>-33702  -  This group name already
    exists.<br/>-33707  -  This MAC List already exists.<br/>-33729  -  Default IpGroup not allowed to
    be edited.<br/>-33749  -  Duplicate MAC addresses exist in the MAC address list of the MAC
    group.<br/>-33816  -  Default domain group not allowed to be edited.<br/>-33819  -  This domain
    group has wrong type of domain.<br/>-33822  -  This domain group has wrong domain or invalid format
    port.

    Args:
        omadac_id (str):
        site_template_id (str):
        group_type (str):
        group_id (str):
        body (CreateGroupOpenApiVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_template_id=site_template_id,
        group_type=group_type,
        group_id=group_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_template_id: str,
    group_type: str,
    group_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: CreateGroupOpenApiVO,
) -> Response[Any]:
    """Modify an exist group profile template

     Modify an exist group profile template with the given params.<br/><br/>The interface requires one of
    the permissions: <br/>Global Site Template Manager Modify<br/><br/>The possible error code for the
    interface in the returned body is one of the following error codes (non generic error codes):
    <br/>-33009  -  This site template does not exist.<br/>-33702  -  This group name already
    exists.<br/>-33707  -  This MAC List already exists.<br/>-33729  -  Default IpGroup not allowed to
    be edited.<br/>-33749  -  Duplicate MAC addresses exist in the MAC address list of the MAC
    group.<br/>-33816  -  Default domain group not allowed to be edited.<br/>-33819  -  This domain
    group has wrong type of domain.<br/>-33822  -  This domain group has wrong domain or invalid format
    port.

    Args:
        omadac_id (str):
        site_template_id (str):
        group_type (str):
        group_id (str):
        body (CreateGroupOpenApiVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_template_id=site_template_id,
        group_type=group_type,
        group_id=group_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
