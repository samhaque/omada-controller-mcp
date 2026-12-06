from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.select_macs_with_vlan_vo import SelectMacsWithVlanVO
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_template_id: str,
    network_id: str,
    *,
    body: SelectMacsWithVlanVO,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/openapi/v1/{omadac_id}/sitetemplates/{site_template_id}/networks/{network_id}/devices/ports".format(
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
    body: SelectMacsWithVlanVO,
) -> Response[Any]:
    """Get the port information of the selected device templates when modifying the network for site
    template

     Get the port information of the selected device templates when modifying the network for site
    template.<br/><br/>The interface requires one of the permissions: <br/>Global Site Template Manager
    View Only

    Args:
        omadac_id (str):
        site_template_id (str):
        network_id (str):
        body (SelectMacsWithVlanVO):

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
    body: SelectMacsWithVlanVO,
) -> Response[Any]:
    """Get the port information of the selected device templates when modifying the network for site
    template

     Get the port information of the selected device templates when modifying the network for site
    template.<br/><br/>The interface requires one of the permissions: <br/>Global Site Template Manager
    View Only

    Args:
        omadac_id (str):
        site_template_id (str):
        network_id (str):
        body (SelectMacsWithVlanVO):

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
