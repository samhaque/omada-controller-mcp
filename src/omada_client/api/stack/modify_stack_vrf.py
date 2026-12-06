from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.modify_osw_vrf_open_api_vo import ModifyOswVrfOpenApiVO
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    stack_id: str,
    vrf_id: str,
    *,
    body: ModifyOswVrfOpenApiVO,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/stacks/{stack_id}/vrfs/{vrf_id}".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            stack_id=quote(str(stack_id), safe=""),
            vrf_id=quote(str(vrf_id), safe=""),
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
    stack_id: str,
    vrf_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: ModifyOswVrfOpenApiVO,
) -> Response[Any]:
    """Modify an existing stack vrf

     Modify an existing stack vrf<br/><br/>The interface requires one of the permissions: <br/>Site
    Device Manager Modify<br/><br/>The possible error code for the interface in the returned body is one
    of the following error codes (non generic error codes): <br/>-39700  -  Switch does not
    exist<br/>-39948  -  The default VRF cannot be edited.<br/>-39971  -  This switch VRF Name already
    exists.<br/>-39973  -  This VRF is being used by other IPv6 functions and the IPv6 address-family
    cannot be disabled.<br/>-39975  -  Switch VRF does not exist.<br/>-40200  -  This switch stack is
    not existed.

    Args:
        omadac_id (str):
        site_id (str):
        stack_id (str):
        vrf_id (str):
        body (ModifyOswVrfOpenApiVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        stack_id=stack_id,
        vrf_id=vrf_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_id: str,
    stack_id: str,
    vrf_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: ModifyOswVrfOpenApiVO,
) -> Response[Any]:
    """Modify an existing stack vrf

     Modify an existing stack vrf<br/><br/>The interface requires one of the permissions: <br/>Site
    Device Manager Modify<br/><br/>The possible error code for the interface in the returned body is one
    of the following error codes (non generic error codes): <br/>-39700  -  Switch does not
    exist<br/>-39948  -  The default VRF cannot be edited.<br/>-39971  -  This switch VRF Name already
    exists.<br/>-39973  -  This VRF is being used by other IPv6 functions and the IPv6 address-family
    cannot be disabled.<br/>-39975  -  Switch VRF does not exist.<br/>-40200  -  This switch stack is
    not existed.

    Args:
        omadac_id (str):
        site_id (str):
        stack_id (str):
        vrf_id (str):
        body (ModifyOswVrfOpenApiVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        stack_id=stack_id,
        vrf_id=vrf_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
