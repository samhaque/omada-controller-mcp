from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.osw_cable_test_testing_port_open_api_vo import (
    OswCableTestTestingPortOpenApiVO,
)
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    stack_id: str,
    *,
    body: OswCableTestTestingPortOpenApiVO,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/cable-test/stacks/{stack_id}/start".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            stack_id=quote(str(stack_id), safe=""),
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
    stack_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: OswCableTestTestingPortOpenApiVO,
) -> Response[Any]:
    """Start stack cable test

     Start stack cable test.<br/><br/>The interface requires one of the permissions: <br/>Site Device
    Manager Modify<br/><br/>The possible error code for the interface in the returned body is one of the
    following error codes (non generic error codes): <br/>-39701  -  This port does not exist<br/>-39753
    -  This switch does not support the cable test.<br/>-39754  -  SFP port cannot be
    selected.<br/>-39755  -  Disabled port cannot be selected.<br/>-39756  -  Uplink port cannot be
    selected.<br/>-39757  -  This switch is running a cable test.<br/>-39810  -  Stacking port cannot be
    selected.<br/>-40200  -  This switch stack is not existed.

    Args:
        omadac_id (str):
        site_id (str):
        stack_id (str):
        body (OswCableTestTestingPortOpenApiVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        stack_id=stack_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_id: str,
    stack_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: OswCableTestTestingPortOpenApiVO,
) -> Response[Any]:
    """Start stack cable test

     Start stack cable test.<br/><br/>The interface requires one of the permissions: <br/>Site Device
    Manager Modify<br/><br/>The possible error code for the interface in the returned body is one of the
    following error codes (non generic error codes): <br/>-39701  -  This port does not exist<br/>-39753
    -  This switch does not support the cable test.<br/>-39754  -  SFP port cannot be
    selected.<br/>-39755  -  Disabled port cannot be selected.<br/>-39756  -  Uplink port cannot be
    selected.<br/>-39757  -  This switch is running a cable test.<br/>-39810  -  Stacking port cannot be
    selected.<br/>-40200  -  This switch stack is not existed.

    Args:
        omadac_id (str):
        site_id (str):
        stack_id (str):
        body (OswCableTestTestingPortOpenApiVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        stack_id=stack_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
