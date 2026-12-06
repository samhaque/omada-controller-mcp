from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.gateway_template_port_setting_config import (
    GatewayTemplatePortSettingConfig,
)
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_template_id: str,
    device_template_id: str,
    port: str,
    *,
    body: GatewayTemplatePortSettingConfig,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/openapi/v1/{omadac_id}/sitetemplates/{site_template_id}/gatewaytemplates/{device_template_id}/ports/{port}/config".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_template_id=quote(str(site_template_id), safe=""),
            device_template_id=quote(str(device_template_id), safe=""),
            port=quote(str(port), safe=""),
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
    device_template_id: str,
    port: str,
    *,
    client: AuthenticatedClient | Client,
    body: GatewayTemplatePortSettingConfig,
) -> Response[Any]:
    """Modify gateway template port config

     Modify gateway template port config<br/><br/>The interface requires one of the permissions:
    <br/>Global Site Template Manager Modify<br/><br/>The possible error code for the interface in the
    returned body is one of the following error codes (non generic error codes): <br/>-39501  -  This
    gateway does not exist.<br/>-39507  -  Gateway mirroring port reaches max limit.<br/>-39706  -
    Please choose at least one port or LAG to be mirrored.<br/>-39718  -  Mirrored ports contain invalid
    port.

    Args:
        omadac_id (str):
        site_template_id (str):
        device_template_id (str):
        port (str):
        body (GatewayTemplatePortSettingConfig):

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
        port=port,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_template_id: str,
    device_template_id: str,
    port: str,
    *,
    client: AuthenticatedClient | Client,
    body: GatewayTemplatePortSettingConfig,
) -> Response[Any]:
    """Modify gateway template port config

     Modify gateway template port config<br/><br/>The interface requires one of the permissions:
    <br/>Global Site Template Manager Modify<br/><br/>The possible error code for the interface in the
    returned body is one of the following error codes (non generic error codes): <br/>-39501  -  This
    gateway does not exist.<br/>-39507  -  Gateway mirroring port reaches max limit.<br/>-39706  -
    Please choose at least one port or LAG to be mirrored.<br/>-39718  -  Mirrored ports contain invalid
    port.

    Args:
        omadac_id (str):
        site_template_id (str):
        device_template_id (str):
        port (str):
        body (GatewayTemplatePortSettingConfig):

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
        port=port,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
