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
    vpn_id: str,
    *,
    filters_status: str | Unset = UNSET,
    search_key: str | Unset = UNSET,
    page: int,
    page_size: int,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["filters.status"] = filters_status

    params["searchKey"] = search_key

    params["page"] = page

    params["pageSize"] = page_size

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/setting/vpn/stats/s2s/{vpn_id}/peer".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            vpn_id=quote(str(vpn_id), safe=""),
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
    vpn_id: str,
    *,
    client: AuthenticatedClient | Client,
    filters_status: str | Unset = UNSET,
    search_key: str | Unset = UNSET,
    page: int,
    page_size: int,
) -> Response[Any]:
    """Get VPN Site-to-Site's peers status list

     Get VPN Site-to-Site's peers status list by VPN ID.<br/><br/>The interface requires one of the
    permissions: <br/>Site Settings Manager View Only<br/>Network Config Page View Only

    Args:
        omadac_id (str):
        site_id (str):
        vpn_id (str):
        filters_status (str | Unset):
        search_key (str | Unset):
        page (int):
        page_size (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        vpn_id=vpn_id,
        filters_status=filters_status,
        search_key=search_key,
        page=page,
        page_size=page_size,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_id: str,
    vpn_id: str,
    *,
    client: AuthenticatedClient | Client,
    filters_status: str | Unset = UNSET,
    search_key: str | Unset = UNSET,
    page: int,
    page_size: int,
) -> Response[Any]:
    """Get VPN Site-to-Site's peers status list

     Get VPN Site-to-Site's peers status list by VPN ID.<br/><br/>The interface requires one of the
    permissions: <br/>Site Settings Manager View Only<br/>Network Config Page View Only

    Args:
        omadac_id (str):
        site_id (str):
        vpn_id (str):
        filters_status (str | Unset):
        search_key (str | Unset):
        page (int):
        page_size (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        vpn_id=vpn_id,
        filters_status=filters_status,
        search_key=search_key,
        page=page,
        page_size=page_size,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
