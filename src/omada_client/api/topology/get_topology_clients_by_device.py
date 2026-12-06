from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...types import UNSET, Response


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    mac: str,
    *,
    filters_type: str,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["filters.type"] = filters_type

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/openapi/v2/{omadac_id}/sites/{site_id}/topology/devices/{mac}/all-clients".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            mac=quote(str(mac), safe=""),
        ),
        "params": params,
    }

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
    mac: str,
    *,
    client: AuthenticatedClient | Client,
    filters_type: str,
) -> Response[Any]:
    """Get the clients by device

     Get the clients in topology of the device with the given omadacId , siteId and device
    Mac.<br/><br/>The interface requires one of the permissions: <br/>Site Map Manager View
    Only<br/>Site Dashboard Manager View Only<br/><br/>The possible error code for the interface in the
    returned body is one of the following error codes (non generic error codes): <br/>-33004  -
    Operation failed because other operations (site copying, restoring, template synchronizing, etc.)
    are being performed on this site. Please wait and try again later.

    Args:
        omadac_id (str):
        site_id (str):
        mac (str):
        filters_type (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        mac=mac,
        filters_type=filters_type,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_id: str,
    mac: str,
    *,
    client: AuthenticatedClient | Client,
    filters_type: str,
) -> Response[Any]:
    """Get the clients by device

     Get the clients in topology of the device with the given omadacId , siteId and device
    Mac.<br/><br/>The interface requires one of the permissions: <br/>Site Map Manager View
    Only<br/>Site Dashboard Manager View Only<br/><br/>The possible error code for the interface in the
    returned body is one of the following error codes (non generic error codes): <br/>-33004  -
    Operation failed because other operations (site copying, restoring, template synchronizing, etc.)
    are being performed on this site. Please wait and try again later.

    Args:
        omadac_id (str):
        site_id (str):
        mac (str):
        filters_type (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        mac=mac,
        filters_type=filters_type,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
