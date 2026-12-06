from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    client_mac: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/clients/{client_mac}/block".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            client_mac=quote(str(client_mac), safe=""),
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
    site_id: str,
    client_mac: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any]:
    """Block the client

     Block the client.<br/><br/>The interface requires one of the permissions: <br/>Site Clients Manager
    Modify<br/>Site Insight Manager Modify<br/><br/>The possible error code for the interface in the
    returned body is one of the following error codes (non generic error codes): <br/>-41002  -  This
    client does not exist.<br/>-41003  -  The number of clients to be blocked has reached the
    limit.<br/>-41023  -  Clients locked to wireless device cannot be blocked.<br/>-41024  -  This
    device is installed with the controller and cannot be blocked.<br/>-41026  -  The Agile Series
    Switch cannot block clients.

    Args:
        omadac_id (str):
        site_id (str):
        client_mac (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        client_mac=client_mac,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_id: str,
    client_mac: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any]:
    """Block the client

     Block the client.<br/><br/>The interface requires one of the permissions: <br/>Site Clients Manager
    Modify<br/>Site Insight Manager Modify<br/><br/>The possible error code for the interface in the
    returned body is one of the following error codes (non generic error codes): <br/>-41002  -  This
    client does not exist.<br/>-41003  -  The number of clients to be blocked has reached the
    limit.<br/>-41023  -  Clients locked to wireless device cannot be blocked.<br/>-41024  -  This
    device is installed with the controller and cannot be blocked.<br/>-41026  -  The Agile Series
    Switch cannot block clients.

    Args:
        omadac_id (str):
        site_id (str):
        client_mac (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        client_mac=client_mac,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
