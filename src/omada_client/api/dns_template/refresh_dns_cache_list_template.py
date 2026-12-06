from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.dns_cache_query_open_api_vo import DnsCacheQueryOpenApiVO
from ...types import UNSET, Response


def _get_kwargs(
    omadac_id: str,
    site_template_id: str,
    *,
    arg4: DnsCacheQueryOpenApiVO,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_arg4 = arg4.to_dict()
    params.update(json_arg4)

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/openapi/v1/{omadac_id}/sitetemplates/{site_template_id}/setting/service/dns-cache-data/refresh".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_template_id=quote(str(site_template_id), safe=""),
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
    site_template_id: str,
    *,
    client: AuthenticatedClient | Client,
    arg4: DnsCacheQueryOpenApiVO,
) -> Response[Any]:
    """Refresh dns cache list

     Send refresh command to devices and refresh dns cache list.<br/><br/>The interface requires one of
    the permissions: <br/>Global Site Template Manager Modify<br/><br/>The possible error code for the
    interface in the returned body is one of the following error codes (non generic error codes):
    <br/>-33011  -  Operation failed because other operations are being performed on this site template.
    Please wait and try again later.<br/>-34548  -  No data. Please enable DNS Cache first.<br/>-34549
    -  No data. Please make sure the gateway is online.<br/>-39501  -  This gateway does not exist.

    Args:
        omadac_id (str):
        site_template_id (str):
        arg4 (DnsCacheQueryOpenApiVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_template_id=site_template_id,
        arg4=arg4,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_template_id: str,
    *,
    client: AuthenticatedClient | Client,
    arg4: DnsCacheQueryOpenApiVO,
) -> Response[Any]:
    """Refresh dns cache list

     Send refresh command to devices and refresh dns cache list.<br/><br/>The interface requires one of
    the permissions: <br/>Global Site Template Manager Modify<br/><br/>The possible error code for the
    interface in the returned body is one of the following error codes (non generic error codes):
    <br/>-33011  -  Operation failed because other operations are being performed on this site template.
    Please wait and try again later.<br/>-34548  -  No data. Please enable DNS Cache first.<br/>-34549
    -  No data. Please make sure the gateway is online.<br/>-39501  -  This gateway does not exist.

    Args:
        omadac_id (str):
        site_template_id (str):
        arg4 (DnsCacheQueryOpenApiVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_template_id=site_template_id,
        arg4=arg4,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
