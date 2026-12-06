from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...types import UNSET, Response, Unset


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    *,
    page: int,
    page_size: int,
    search_key: str | Unset = UNSET,
    sorts_user_name: str | Unset = UNSET,
    sorts_ip: str | Unset = UNSET,
    sorts_left_lock_time: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["page"] = page

    params["pageSize"] = page_size

    params["searchKey"] = search_key

    params["sorts.userName"] = sorts_user_name

    params["sorts.ip"] = sorts_ip

    params["sorts.leftLockTime"] = sorts_left_lock_time

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/vpn/ssl-vpn-server/locked-users".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
        ),
        "params": params,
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
    *,
    client: AuthenticatedClient | Client,
    page: int,
    page_size: int,
    search_key: str | Unset = UNSET,
    sorts_user_name: str | Unset = UNSET,
    sorts_ip: str | Unset = UNSET,
    sorts_left_lock_time: str | Unset = UNSET,
) -> Response[Any]:
    """Get locked user list for SSL VPN server

     Get locked user list for SSL VPN server.<br/><br/>The interface requires one of the permissions:
    <br/>Site Settings Manager View Only<br/>Network Config Page View Only<br/><br/>The possible error
    code for the interface in the returned body is one of the following error codes (non generic error
    codes): <br/>-43008  -  The current gateway model or firmware version does not support SSL VPN
    configuration.

    Args:
        omadac_id (str):
        site_id (str):
        page (int):
        page_size (int):
        search_key (str | Unset):
        sorts_user_name (str | Unset):
        sorts_ip (str | Unset):
        sorts_left_lock_time (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        page=page,
        page_size=page_size,
        search_key=search_key,
        sorts_user_name=sorts_user_name,
        sorts_ip=sorts_ip,
        sorts_left_lock_time=sorts_left_lock_time,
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
    page: int,
    page_size: int,
    search_key: str | Unset = UNSET,
    sorts_user_name: str | Unset = UNSET,
    sorts_ip: str | Unset = UNSET,
    sorts_left_lock_time: str | Unset = UNSET,
) -> Response[Any]:
    """Get locked user list for SSL VPN server

     Get locked user list for SSL VPN server.<br/><br/>The interface requires one of the permissions:
    <br/>Site Settings Manager View Only<br/>Network Config Page View Only<br/><br/>The possible error
    code for the interface in the returned body is one of the following error codes (non generic error
    codes): <br/>-43008  -  The current gateway model or firmware version does not support SSL VPN
    configuration.

    Args:
        omadac_id (str):
        site_id (str):
        page (int):
        page_size (int):
        search_key (str | Unset):
        sorts_user_name (str | Unset):
        sorts_ip (str | Unset):
        sorts_left_lock_time (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        page=page,
        page_size=page_size,
        search_key=search_key,
        sorts_user_name=sorts_user_name,
        sorts_ip=sorts_ip,
        sorts_left_lock_time=sorts_left_lock_time,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
