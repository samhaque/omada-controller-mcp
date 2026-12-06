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
    portals: str,
    search_key: str | Unset = UNSET,
    file_type: str,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["portals"] = portals

    params["searchKey"] = search_key

    params["fileType"] = file_type

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/files/hotspot/local-users".format(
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
    portals: str,
    search_key: str | Unset = UNSET,
    file_type: str,
) -> Response[Any]:
    """Download local user file (excel or csv) by localhost

     Download local user file (excel or csv) by localhost.<br/><br/>The interface requires one of the
    permissions: <br/>Site Hotspot Manager Modify<br/><br/>The possible error code for the interface in
    the returned body is one of the following error codes (non generic error codes): <br/>-1  -
    Something went wrong. Please try again later or contact our technical support.<br/>-1001  -  Invalid
    request parameters.<br/>-33000  -  This site does not exist.

    Args:
        omadac_id (str):
        site_id (str):
        portals (str):
        search_key (str | Unset):
        file_type (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        portals=portals,
        search_key=search_key,
        file_type=file_type,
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
    portals: str,
    search_key: str | Unset = UNSET,
    file_type: str,
) -> Response[Any]:
    """Download local user file (excel or csv) by localhost

     Download local user file (excel or csv) by localhost.<br/><br/>The interface requires one of the
    permissions: <br/>Site Hotspot Manager Modify<br/><br/>The possible error code for the interface in
    the returned body is one of the following error codes (non generic error codes): <br/>-1  -
    Something went wrong. Please try again later or contact our technical support.<br/>-1001  -  Invalid
    request parameters.<br/>-33000  -  This site does not exist.

    Args:
        omadac_id (str):
        site_id (str):
        portals (str):
        search_key (str | Unset):
        file_type (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        portals=portals,
        search_key=search_key,
        file_type=file_type,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
