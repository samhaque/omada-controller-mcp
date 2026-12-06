from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.ap_move_site_open_api_vo import ApMoveSiteOpenApiVO
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    *,
    body: ApMoveSiteOpenApiVO,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/aps/site-move".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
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
    *,
    client: AuthenticatedClient | Client,
    body: ApMoveSiteOpenApiVO,
) -> Response[Any]:
    """Move aps to another site

     Move aps to another site. If you want to move networked bridge APs, ensure all APs in the bridge
    network are in movable state and move them at the same time. This interface will not move non-AP
    devices.<br/><br/>The interface requires one of the permissions: <br/>Site Device Manager
    Modify<br/><br/>The possible error code for the interface in the returned body is one of the
    following error codes (non generic error codes): <br/>-1005  -  Operation forbidden.<br/>-33000  -
    This site does not exist.<br/>-39050  -  This device does not exist.<br/>-39081  -  The device is
    already in the target site.<br/>-39094  -  The site type does not match the device series, pro site
    can only manage Omada Pro device.<br/>-39095  -  The site type does not match the device series,
    basic site can only manage Omada device.<br/>-39363  -  Cannot move the bridge AP(s). Please ensure
    all the APs in the bridge network are in movable state and move them at the same time.<br/>-44261  -
    The device does not support cluster and can only be adopted to its own site.

    Args:
        omadac_id (str):
        site_id (str):
        body (ApMoveSiteOpenApiVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: ApMoveSiteOpenApiVO,
) -> Response[Any]:
    """Move aps to another site

     Move aps to another site. If you want to move networked bridge APs, ensure all APs in the bridge
    network are in movable state and move them at the same time. This interface will not move non-AP
    devices.<br/><br/>The interface requires one of the permissions: <br/>Site Device Manager
    Modify<br/><br/>The possible error code for the interface in the returned body is one of the
    following error codes (non generic error codes): <br/>-1005  -  Operation forbidden.<br/>-33000  -
    This site does not exist.<br/>-39050  -  This device does not exist.<br/>-39081  -  The device is
    already in the target site.<br/>-39094  -  The site type does not match the device series, pro site
    can only manage Omada Pro device.<br/>-39095  -  The site type does not match the device series,
    basic site can only manage Omada device.<br/>-39363  -  Cannot move the bridge AP(s). Please ensure
    all the APs in the bridge network are in movable state and move them at the same time.<br/>-44261  -
    The device does not support cluster and can only be adopted to its own site.

    Args:
        omadac_id (str):
        site_id (str):
        body (ApMoveSiteOpenApiVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
