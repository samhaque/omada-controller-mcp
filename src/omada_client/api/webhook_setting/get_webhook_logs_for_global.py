from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...types import UNSET, Response


def _get_kwargs(
    omadac_id: str,
    *,
    page: int,
    page_size: int,
    filters_webhook_id: str,
    filters_time_start: int,
    filters_time_end: int,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["page"] = page

    params["pageSize"] = page_size

    params["filters.webhookId"] = filters_webhook_id

    params["filters.timeStart"] = filters_time_start

    params["filters.timeEnd"] = filters_time_end

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/openapi/v1/{omadac_id}/webhook/settings/dispatch-logs".format(
            omadac_id=quote(str(omadac_id), safe=""),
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
    *,
    client: AuthenticatedClient | Client,
    page: int,
    page_size: int,
    filters_webhook_id: str,
    filters_time_start: int,
    filters_time_end: int,
) -> Response[Any]:
    """Get global webhook dispatch log list

     Get global webhook dispatch log list.The template of webhook message is display at Open API Access
    Guide#5.3.1 Webhook Message Template.<br/><br/>The interface requires one of the permissions:
    <br/>Global Webhook Manager View Only

    Args:
        omadac_id (str):
        page (int):
        page_size (int):
        filters_webhook_id (str):
        filters_time_start (int):
        filters_time_end (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        page=page,
        page_size=page_size,
        filters_webhook_id=filters_webhook_id,
        filters_time_start=filters_time_start,
        filters_time_end=filters_time_end,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    *,
    client: AuthenticatedClient | Client,
    page: int,
    page_size: int,
    filters_webhook_id: str,
    filters_time_start: int,
    filters_time_end: int,
) -> Response[Any]:
    """Get global webhook dispatch log list

     Get global webhook dispatch log list.The template of webhook message is display at Open API Access
    Guide#5.3.1 Webhook Message Template.<br/><br/>The interface requires one of the permissions:
    <br/>Global Webhook Manager View Only

    Args:
        omadac_id (str):
        page (int):
        page_size (int):
        filters_webhook_id (str):
        filters_time_start (int):
        filters_time_end (int):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        page=page,
        page_size=page_size,
        filters_webhook_id=filters_webhook_id,
        filters_time_start=filters_time_start,
        filters_time_end=filters_time_end,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
