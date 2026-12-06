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
    sorts_name: str | Unset = UNSET,
    sorts_create_time: str | Unset = UNSET,
    sorts_answer_num: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["sorts.name"] = sorts_name

    params["sorts.createTime"] = sorts_create_time

    params["sorts.answerNum"] = sorts_answer_num

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/hotspot/surveys".format(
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
    sorts_name: str | Unset = UNSET,
    sorts_create_time: str | Unset = UNSET,
    sorts_answer_num: str | Unset = UNSET,
) -> Response[Any]:
    """Get authentication survey list

     Get authentication survey list in a site by the given omadacId, siteId.<br/><br/>The interface
    requires one of the permissions: <br/>Site Hotspot Manager View Only

    Args:
        omadac_id (str):
        site_id (str):
        sorts_name (str | Unset):
        sorts_create_time (str | Unset):
        sorts_answer_num (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        sorts_name=sorts_name,
        sorts_create_time=sorts_create_time,
        sorts_answer_num=sorts_answer_num,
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
    sorts_name: str | Unset = UNSET,
    sorts_create_time: str | Unset = UNSET,
    sorts_answer_num: str | Unset = UNSET,
) -> Response[Any]:
    """Get authentication survey list

     Get authentication survey list in a site by the given omadacId, siteId.<br/><br/>The interface
    requires one of the permissions: <br/>Site Hotspot Manager View Only

    Args:
        omadac_id (str):
        site_id (str):
        sorts_name (str | Unset):
        sorts_create_time (str | Unset):
        sorts_answer_num (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        sorts_name=sorts_name,
        sorts_create_time=sorts_create_time,
        sorts_answer_num=sorts_answer_num,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
