from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.rollback_create_info import RollbackCreateInfo
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    upgrade_log_id: str,
    *,
    body: RollbackCreateInfo,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/openapi/v1/{omadac_id}/logs/{upgrade_log_id}/upgrade/overview/rollback".format(
            omadac_id=quote(str(omadac_id), safe=""),
            upgrade_log_id=quote(str(upgrade_log_id), safe=""),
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
    upgrade_log_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: RollbackCreateInfo,
) -> Response[Any]:
    """Create rollback plan

     You can choose a specific time to create a rollback plan<br/><br/>The interface requires one of the
    permissions: <br/>Site Manual Firmware Upgrade Modify<br/><br/>The possible error code for the
    interface in the returned body is one of the following error codes (non generic error codes):
    <br/>-7131  -  Controller ID not exist.

    Args:
        omadac_id (str):
        upgrade_log_id (str):
        body (RollbackCreateInfo):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        upgrade_log_id=upgrade_log_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    upgrade_log_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: RollbackCreateInfo,
) -> Response[Any]:
    """Create rollback plan

     You can choose a specific time to create a rollback plan<br/><br/>The interface requires one of the
    permissions: <br/>Site Manual Firmware Upgrade Modify<br/><br/>The possible error code for the
    interface in the returned body is one of the following error codes (non generic error codes):
    <br/>-7131  -  Controller ID not exist.

    Args:
        omadac_id (str):
        upgrade_log_id (str):
        body (RollbackCreateInfo):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        upgrade_log_id=upgrade_log_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
