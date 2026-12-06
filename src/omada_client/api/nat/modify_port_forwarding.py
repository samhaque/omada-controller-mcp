from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.port_forwarding_config import PortForwardingConfig
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    port_forwarding_id: str,
    *,
    body: PortForwardingConfig,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "put",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/nat/port-forwardings/{port_forwarding_id}".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            port_forwarding_id=quote(str(port_forwarding_id), safe=""),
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
    port_forwarding_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PortForwardingConfig,
) -> Response[Any]:
    """Modify port forwarding

     Modify port forwarding.<br/><br/>The interface requires one of the permissions: <br/>Site Settings
    Manager Modify<br/>Network Config Page Modify<br/>Site Device Manager Modify<br/><br/>The possible
    error code for the interface in the returned body is one of the following error codes (non generic
    error codes): <br/>-33474  -  This feature is not supported for the DS-Lite or Map-E WAN connection
    types.<br/>-34201  -  Only one DMZ rule is allowed for one WAN port.<br/>-34209  -  Cannot create a
    port forwarding rule with the same Interface, Source Port, and WAN IP as an existing one. Please
    modify.<br/>-34245  -  The limited IP address range conflict.<br/>-34259  -  The Gateway does not
    support WAN IP in Portforwarding<br/>-34260  -  The Gateway does not support select Virtual WAN in
    Portforwarding<br/>-34261  -  The source port already exists for the chosen interface(s). Please
    change the source port.

    Args:
        omadac_id (str):
        site_id (str):
        port_forwarding_id (str):
        body (PortForwardingConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        port_forwarding_id=port_forwarding_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_id: str,
    port_forwarding_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: PortForwardingConfig,
) -> Response[Any]:
    """Modify port forwarding

     Modify port forwarding.<br/><br/>The interface requires one of the permissions: <br/>Site Settings
    Manager Modify<br/>Network Config Page Modify<br/>Site Device Manager Modify<br/><br/>The possible
    error code for the interface in the returned body is one of the following error codes (non generic
    error codes): <br/>-33474  -  This feature is not supported for the DS-Lite or Map-E WAN connection
    types.<br/>-34201  -  Only one DMZ rule is allowed for one WAN port.<br/>-34209  -  Cannot create a
    port forwarding rule with the same Interface, Source Port, and WAN IP as an existing one. Please
    modify.<br/>-34245  -  The limited IP address range conflict.<br/>-34259  -  The Gateway does not
    support WAN IP in Portforwarding<br/>-34260  -  The Gateway does not support select Virtual WAN in
    Portforwarding<br/>-34261  -  The source port already exists for the chosen interface(s). Please
    change the source port.

    Args:
        omadac_id (str):
        site_id (str):
        port_forwarding_id (str):
        body (PortForwardingConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        port_forwarding_id=port_forwarding_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
