from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.apn_profile_config import ApnProfileConfig
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    gateway_mac: str,
    *,
    body: ApnProfileConfig,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/gateways/{gateway_mac}/profiles/apns".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            gateway_mac=quote(str(gateway_mac), safe=""),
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
    gateway_mac: str,
    *,
    client: AuthenticatedClient | Client,
    body: ApnProfileConfig,
) -> Response[Any]:
    """Create a new APN profile by mac

     Create a new APN profile by mac with the given params.<br/><br/>The interface requires one of the
    permissions: <br/>Site Device Manager View Only<br/>Site Settings Manager Modify<br/><br/>The
    possible error code for the interface in the returned body is one of the following error codes (non
    generic error codes): <br/>-33004  -  Operation failed because other operations (site copying,
    restoring, template synchronizing, etc.) are being performed on this site. Please wait and try again
    later.<br/>-33506  -  This Profile name already exists.<br/>-33553  -  The LTE WAN or Cellular WAN
    port is configured with IPv6 network. Please re-select the APN Profile of IPv6 mode.<br/>-33798  -
    The number of APN Profile has reached the limit.

    Args:
        omadac_id (str):
        site_id (str):
        gateway_mac (str):
        body (ApnProfileConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        gateway_mac=gateway_mac,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_id: str,
    gateway_mac: str,
    *,
    client: AuthenticatedClient | Client,
    body: ApnProfileConfig,
) -> Response[Any]:
    """Create a new APN profile by mac

     Create a new APN profile by mac with the given params.<br/><br/>The interface requires one of the
    permissions: <br/>Site Device Manager View Only<br/>Site Settings Manager Modify<br/><br/>The
    possible error code for the interface in the returned body is one of the following error codes (non
    generic error codes): <br/>-33004  -  Operation failed because other operations (site copying,
    restoring, template synchronizing, etc.) are being performed on this site. Please wait and try again
    later.<br/>-33506  -  This Profile name already exists.<br/>-33553  -  The LTE WAN or Cellular WAN
    port is configured with IPv6 network. Please re-select the APN Profile of IPv6 mode.<br/>-33798  -
    The number of APN Profile has reached the limit.

    Args:
        omadac_id (str):
        site_id (str):
        gateway_mac (str):
        body (ApnProfileConfig):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        gateway_mac=gateway_mac,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
