from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.create_dhcp_reservation_open_api_vo import CreateDhcpReservationOpenApiVO
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    mac: str,
    *,
    body: CreateDhcpReservationOpenApiVO,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/setting/service/dhcp/{mac}".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            mac=quote(str(mac), safe=""),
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
    mac: str,
    *,
    client: AuthenticatedClient | Client,
    body: CreateDhcpReservationOpenApiVO,
) -> Response[Any]:
    """Modify an exist DHCP reservation

     Modify an exist DHCP reservation with the given params.<br/><br/>The interface requires one of the
    permissions: <br/>Site Settings Manager Modify<br/>Network Config Page Modify<br/>Site Device
    Manager Modify<br/><br/>The possible error code for the interface in the returned body is one of the
    following error codes (non generic error codes): <br/>-33000  -  This site does not
    exist.<br/>-33004  -  Operation failed because other operations (site copying, restoring, template
    synchronizing, etc.) are being performed on this site. Please wait and try again later.<br/>-33503
    -  This network does not exist.<br/>-34511  -  The number of DHCP Reservation entries has reached
    the limit.<br/>-34512  -  Invalid network. Please select a network with the purpose selected as
    Interface.<br/>-34513  -  Enter an IP address within the Network IP range.<br/>-34514  -  This IP
    address conflicts with an existing DHCP Reservation entry.<br/>-34515  -  This MAC address conflicts
    with an existing DHCP Reservation entry.<br/>-34520  -  The LAN network in this entry does not
    exist, please reconfigure the DHCP reservation entry.<br/>-34522  -  This IP address of DHCP
    Reservation conflicts with a reserved static IP-MAC binding.<br/>-34543  -  The IP cannot be the
    same as the LAN network IP.

    Args:
        omadac_id (str):
        site_id (str):
        mac (str):
        body (CreateDhcpReservationOpenApiVO):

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
        body=body,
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
    body: CreateDhcpReservationOpenApiVO,
) -> Response[Any]:
    """Modify an exist DHCP reservation

     Modify an exist DHCP reservation with the given params.<br/><br/>The interface requires one of the
    permissions: <br/>Site Settings Manager Modify<br/>Network Config Page Modify<br/>Site Device
    Manager Modify<br/><br/>The possible error code for the interface in the returned body is one of the
    following error codes (non generic error codes): <br/>-33000  -  This site does not
    exist.<br/>-33004  -  Operation failed because other operations (site copying, restoring, template
    synchronizing, etc.) are being performed on this site. Please wait and try again later.<br/>-33503
    -  This network does not exist.<br/>-34511  -  The number of DHCP Reservation entries has reached
    the limit.<br/>-34512  -  Invalid network. Please select a network with the purpose selected as
    Interface.<br/>-34513  -  Enter an IP address within the Network IP range.<br/>-34514  -  This IP
    address conflicts with an existing DHCP Reservation entry.<br/>-34515  -  This MAC address conflicts
    with an existing DHCP Reservation entry.<br/>-34520  -  The LAN network in this entry does not
    exist, please reconfigure the DHCP reservation entry.<br/>-34522  -  This IP address of DHCP
    Reservation conflicts with a reserved static IP-MAC binding.<br/>-34543  -  The IP cannot be the
    same as the LAN network IP.

    Args:
        omadac_id (str):
        site_id (str):
        mac (str):
        body (CreateDhcpReservationOpenApiVO):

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
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
