from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_template_id: str,
    device_template_id: str,
    network_id: str,
    vlan: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/openapi/v1/{omadac_id}/sitetemplates/{site_template_id}/switchtemplates/{device_template_id}/port-lag-networks/{network_id}/vlan/{vlan}".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_template_id=quote(str(site_template_id), safe=""),
            device_template_id=quote(str(device_template_id), safe=""),
            network_id=quote(str(network_id), safe=""),
            vlan=quote(str(vlan), safe=""),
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
    site_template_id: str,
    device_template_id: str,
    network_id: str,
    vlan: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any]:
    """Get the switch template's ports and LAGs that the network affects

     Get the switch template's ports and LAGs that the network affects.<br/><br/>The interface requires
    one of the permissions: <br/>Global Site Template Manager View Only<br/><br/>The possible error code
    for the interface in the returned body is one of the following error codes (non generic error
    codes): <br/>-33503  -  This network does not exist.<br/>-44402  -  Device template does not exist.

    Args:
        omadac_id (str):
        site_template_id (str):
        device_template_id (str):
        network_id (str):
        vlan (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_template_id=site_template_id,
        device_template_id=device_template_id,
        network_id=network_id,
        vlan=vlan,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_template_id: str,
    device_template_id: str,
    network_id: str,
    vlan: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any]:
    """Get the switch template's ports and LAGs that the network affects

     Get the switch template's ports and LAGs that the network affects.<br/><br/>The interface requires
    one of the permissions: <br/>Global Site Template Manager View Only<br/><br/>The possible error code
    for the interface in the returned body is one of the following error codes (non generic error
    codes): <br/>-33503  -  This network does not exist.<br/>-44402  -  Device template does not exist.

    Args:
        omadac_id (str):
        site_template_id (str):
        device_template_id (str):
        network_id (str):
        vlan (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_template_id=site_template_id,
        device_template_id=device_template_id,
        network_id=network_id,
        vlan=vlan,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
