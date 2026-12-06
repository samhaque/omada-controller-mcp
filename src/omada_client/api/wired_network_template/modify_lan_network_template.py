from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.lan_network_template_open_api_vo import LanNetworkTemplateOpenApiVO
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_template_id: str,
    network_id: str,
    *,
    body: LanNetworkTemplateOpenApiVO,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/openapi/v1/{omadac_id}/sitetemplates/{site_template_id}/lan-networks/{network_id}".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_template_id=quote(str(site_template_id), safe=""),
            network_id=quote(str(network_id), safe=""),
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
    network_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: LanNetworkTemplateOpenApiVO,
) -> Response[Any]:
    """Modify LAN network template

     Modify LAN network template<br/><br/>The interface requires one of the permissions: <br/>Global Site
    Template Manager Modify<br/><br/>The possible error code for the interface in the returned body is
    one of the following error codes (non generic error codes): <br/>-33500  -  Network name already
    existed.<br/>-33501  -  This VLAN ID is already used by the WAN interface.<br/>-33503  -  This
    network does not exist.<br/>-33506  -  This Profile name already exists.<br/>-33506  -  This Profile
    name already exists.<br/>-33527  -  The interface of Default LAN cannot be modified.<br/>-33544  -
    The number of interfaces has reached the limit.<br/>-33545  -  The VLAN Type of Default LAN cannot
    be modified.<br/>-33580  -  The device does not support multiple VLANs.<br/>-33581  -  The device
    does not support RA.<br/>-33582  -  The device does not support custom DHCP Options.<br/>-33583  -
    The device does not support DHCP Next Server.<br/>-33584  -  The device does not support ARP
    Detection.<br/>-34235  -  The VLAN cannot be set to 1 since it is used in OUI Based VLAN rules which
    do not allow VLAN 1.

    Args:
        omadac_id (str):
        site_template_id (str):
        network_id (str):
        body (LanNetworkTemplateOpenApiVO): LANNetworkTemplateOpenApiVO

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_template_id=site_template_id,
        network_id=network_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_template_id: str,
    network_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: LanNetworkTemplateOpenApiVO,
) -> Response[Any]:
    """Modify LAN network template

     Modify LAN network template<br/><br/>The interface requires one of the permissions: <br/>Global Site
    Template Manager Modify<br/><br/>The possible error code for the interface in the returned body is
    one of the following error codes (non generic error codes): <br/>-33500  -  Network name already
    existed.<br/>-33501  -  This VLAN ID is already used by the WAN interface.<br/>-33503  -  This
    network does not exist.<br/>-33506  -  This Profile name already exists.<br/>-33506  -  This Profile
    name already exists.<br/>-33527  -  The interface of Default LAN cannot be modified.<br/>-33544  -
    The number of interfaces has reached the limit.<br/>-33545  -  The VLAN Type of Default LAN cannot
    be modified.<br/>-33580  -  The device does not support multiple VLANs.<br/>-33581  -  The device
    does not support RA.<br/>-33582  -  The device does not support custom DHCP Options.<br/>-33583  -
    The device does not support DHCP Next Server.<br/>-33584  -  The device does not support ARP
    Detection.<br/>-34235  -  The VLAN cannot be set to 1 since it is used in OUI Based VLAN rules which
    do not allow VLAN 1.

    Args:
        omadac_id (str):
        site_template_id (str):
        network_id (str):
        body (LanNetworkTemplateOpenApiVO): LANNetworkTemplateOpenApiVO

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_template_id=site_template_id,
        network_id=network_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
