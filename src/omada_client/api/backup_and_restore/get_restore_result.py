from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...types import Response


def _get_kwargs(
    omadac_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/openapi/v1/{omadac_id}/maintenance/restore/result".format(
            omadac_id=quote(str(omadac_id), safe=""),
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
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any]:
    """Get controller restore result

     Get controller restore result.<br/><br/>The interface requires one of the permissions: <br/>Global
    Other Setting Modify<br/>Maintenance Page Modify<br/><br/>The possible error code for the interface
    in the returned body is one of the following error codes (non generic error codes): <br/>-30028  -
    Operation failed because other operations (backuping, site copying, customer copying, etc.) are
    being performed on this organization. Please wait and try again later.<br/>-30303  -  Failed to
    restore because the file is incompatible.<br/>-30305  -  Failed to restore because of unexpected
    errors. Please try again later.<br/>-30307  -  Invalid configuration file. Please select the
    configuration file of the same integrated gateway model.<br/>-30317  -  Cannot restore a site-level
    backup file into the controller. Please go to global Dashboard > Site List to import<br/>-30318  -
    Invalid file. To restore controller data, please go to Settings > Maintenance > Backup &
    Restore.<br/>-30319  -  Failed to restore due to database anomaly, please try again
    later.<br/>-30326  -  The devices in the customer configuration file are duplicate with the adopted
    devices and cannot be imported.

    Args:
        omadac_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any]:
    """Get controller restore result

     Get controller restore result.<br/><br/>The interface requires one of the permissions: <br/>Global
    Other Setting Modify<br/>Maintenance Page Modify<br/><br/>The possible error code for the interface
    in the returned body is one of the following error codes (non generic error codes): <br/>-30028  -
    Operation failed because other operations (backuping, site copying, customer copying, etc.) are
    being performed on this organization. Please wait and try again later.<br/>-30303  -  Failed to
    restore because the file is incompatible.<br/>-30305  -  Failed to restore because of unexpected
    errors. Please try again later.<br/>-30307  -  Invalid configuration file. Please select the
    configuration file of the same integrated gateway model.<br/>-30317  -  Cannot restore a site-level
    backup file into the controller. Please go to global Dashboard > Site List to import<br/>-30318  -
    Invalid file. To restore controller data, please go to Settings > Maintenance > Backup &
    Restore.<br/>-30319  -  Failed to restore due to database anomaly, please try again
    later.<br/>-30326  -  The devices in the customer configuration file are duplicate with the adopted
    devices and cannot be imported.

    Args:
        omadac_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
