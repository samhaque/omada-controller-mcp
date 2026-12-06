from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    network_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/lan-networks/{network_id}".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            network_id=quote(str(network_id), safe=""),
        ),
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
    network_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any]:
    """Delete LAN network

     Delete LAN network. If returns -33566, use "Query switches that used the Native Network's profile"
    to query these switches.<br/><br/>The interface requires one of the permissions: <br/>Site Settings
    Manager Modify<br/>Network Config Page Modify<br/><br/>The possible error code for the interface in
    the returned body is one of the following error codes (non generic error codes): <br/>-33503  -
    This network does not exist.<br/>-33505  -  Default LAN cannot be deleted.<br/>-33566  -  The
    network has been configured as the switch's native network. Cannot delete the network.<br/>-35200  -
    The LAN network referenced by the IDS/IPS-Allow List cannot be deleted.

    Args:
        omadac_id (str):
        site_id (str):
        network_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        network_id=network_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_id: str,
    network_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any]:
    """Delete LAN network

     Delete LAN network. If returns -33566, use "Query switches that used the Native Network's profile"
    to query these switches.<br/><br/>The interface requires one of the permissions: <br/>Site Settings
    Manager Modify<br/>Network Config Page Modify<br/><br/>The possible error code for the interface in
    the returned body is one of the following error codes (non generic error codes): <br/>-33503  -
    This network does not exist.<br/>-33505  -  Default LAN cannot be deleted.<br/>-33566  -  The
    network has been configured as the switch's native network. Cannot delete the network.<br/>-35200  -
    The LAN network referenced by the IDS/IPS-Allow List cannot be deleted.

    Args:
        omadac_id (str):
        site_id (str):
        network_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        network_id=network_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
