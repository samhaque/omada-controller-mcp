from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.osw_stack_stat_query_open_api_dto import OswStackStatQueryOpenApiDTO
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    stack_id: str,
    *,
    body: OswStackStatQueryOpenApiDTO,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/stat/stack/{stack_id}/chart".format(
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
    body: OswStackStatQueryOpenApiDTO,
) -> Response[Any]:
    """Get stack statistics chart

     Display statistics based on the time granularity calculated by start and end times:
    Within 26 hours, 5 minutes of data is displayed
    26 hours to 7 days 2 hours, showing hourly statistics
    7 days 2 hours to 120 days 2 hours, showing daily statistics
    120 days 2 hours or more, showing weekly statistics
    <br/><br/>The interface requires one of the permissions: <br/>Site Statics Manager View
    Only<br/>Site Device Manager View Only<br/><br/>The possible error code for the interface in the
    returned body is one of the following error codes (non generic error codes): <br/>-1001  -  Invalid
    request parameters.

    Args:
        omadac_id (str):
        site_id (str):
        stack_id (str):
        body (OswStackStatQueryOpenApiDTO):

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
    body: OswStackStatQueryOpenApiDTO,
) -> Response[Any]:
    """Get stack statistics chart

     Display statistics based on the time granularity calculated by start and end times:
    Within 26 hours, 5 minutes of data is displayed
    26 hours to 7 days 2 hours, showing hourly statistics
    7 days 2 hours to 120 days 2 hours, showing daily statistics
    120 days 2 hours or more, showing weekly statistics
    <br/><br/>The interface requires one of the permissions: <br/>Site Statics Manager View
    Only<br/>Site Device Manager View Only<br/><br/>The possible error code for the interface in the
    returned body is one of the following error codes (non generic error codes): <br/>-1001  -  Invalid
    request parameters.

    Args:
        omadac_id (str):
        site_id (str):
        stack_id (str):
        body (OswStackStatQueryOpenApiDTO):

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
