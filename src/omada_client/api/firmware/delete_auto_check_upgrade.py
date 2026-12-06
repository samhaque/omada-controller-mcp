from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    auto_check_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/openapi/v1/{omadac_id}/autoCheck/{auto_check_id}/upgrade".format(
            omadac_id=quote(str(omadac_id), safe=""),
            auto_check_id=quote(str(auto_check_id), safe=""),
        ),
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
    auto_check_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any]:
    """Delete autoCheck upgrade plan

     Delete autoCheck upgrade plan<br/><br/>The interface requires one of the permissions: <br/>Site
    Manual Firmware Upgrade Modify<br/><br/>The possible error code for the interface in the returned
    body is one of the following error codes (non generic error codes): <br/>-1005  -  Operation
    forbidden.<br/>-30028  -  Operation failed because other operations (backuping, site copying,
    customer copying, etc.) are being performed on this organization. Please wait and try again
    later.<br/>-7131  -  Controller ID not exist.

    Args:
        omadac_id (str):
        auto_check_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        auto_check_id=auto_check_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    auto_check_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any]:
    """Delete autoCheck upgrade plan

     Delete autoCheck upgrade plan<br/><br/>The interface requires one of the permissions: <br/>Site
    Manual Firmware Upgrade Modify<br/><br/>The possible error code for the interface in the returned
    body is one of the following error codes (non generic error codes): <br/>-1005  -  Operation
    forbidden.<br/>-30028  -  Operation failed because other operations (backuping, site copying,
    customer copying, etc.) are being performed on this organization. Please wait and try again
    later.<br/>-7131  -  Controller ID not exist.

    Args:
        omadac_id (str):
        auto_check_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        auto_check_id=auto_check_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
