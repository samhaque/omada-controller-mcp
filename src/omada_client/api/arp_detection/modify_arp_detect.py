from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.arp_detect_vo import ArpDetectVO
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    arp_detect_id: str,
    *,
    body: ArpDetectVO,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/arpDetects/{arp_detect_id}".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            arp_detect_id=quote(str(arp_detect_id), safe=""),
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
    arp_detect_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: ArpDetectVO,
) -> Response[Any]:
    """Modify a arp detect

     Modify a arp detect<br/><br/>The interface requires one of the permissions: <br/>Site Settings
    Manager Modify<br/>Network Config Page Modify<br/><br/>The possible error code for the interface in
    the returned body is one of the following error codes (non generic error codes): <br/>0  -
    Success.<br/>-1001  -  Invalid request parameters.<br/>-33004  -  Operation failed because other
    operations (site copying, restoring, template synchronizing, etc.) are being performed on this site.
    Please wait and try again later.<br/>-39821  -  The ARP detection entry does not exist.

    Args:
        omadac_id (str):
        site_id (str):
        arp_detect_id (str):
        body (ArpDetectVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        arp_detect_id=arp_detect_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_id: str,
    arp_detect_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: ArpDetectVO,
) -> Response[Any]:
    """Modify a arp detect

     Modify a arp detect<br/><br/>The interface requires one of the permissions: <br/>Site Settings
    Manager Modify<br/>Network Config Page Modify<br/><br/>The possible error code for the interface in
    the returned body is one of the following error codes (non generic error codes): <br/>0  -
    Success.<br/>-1001  -  Invalid request parameters.<br/>-33004  -  Operation failed because other
    operations (site copying, restoring, template synchronizing, etc.) are being performed on this site.
    Please wait and try again later.<br/>-39821  -  The ARP detection entry does not exist.

    Args:
        omadac_id (str):
        site_id (str):
        arp_detect_id (str):
        body (ArpDetectVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        arp_detect_id=arp_detect_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
