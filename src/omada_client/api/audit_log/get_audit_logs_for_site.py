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
    page: int,
    page_size: int,
    sorts_time: str | Unset = UNSET,
    filters_result: int | Unset = UNSET,
    filters_level: str | Unset = UNSET,
    filters_audit_types: str | Unset = UNSET,
    filters_times: str | Unset = UNSET,
    search_key: str | Unset = UNSET,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    params["page"] = page

    params["pageSize"] = page_size

    params["sorts.time"] = sorts_time

    params["filters.result"] = filters_result

    params["filters.level"] = filters_level

    params["filters.auditTypes"] = filters_audit_types

    params["filters.times"] = filters_times

    params["searchKey"] = search_key

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/audit-logs".format(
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
    page: int,
    page_size: int,
    sorts_time: str | Unset = UNSET,
    filters_result: int | Unset = UNSET,
    filters_level: str | Unset = UNSET,
    filters_audit_types: str | Unset = UNSET,
    filters_times: str | Unset = UNSET,
    search_key: str | Unset = UNSET,
) -> Response[Any]:
    """Get site audit log list

     Get audit logs in site audit page.<br/><br/>The interface requires one of the permissions: <br/>Site
    Log & Audit Log Manager View Only

    Args:
        omadac_id (str):
        site_id (str):
        page (int):
        page_size (int):
        sorts_time (str | Unset):
        filters_result (int | Unset):
        filters_level (str | Unset):
        filters_audit_types (str | Unset):
        filters_times (str | Unset):
        search_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        page=page,
        page_size=page_size,
        sorts_time=sorts_time,
        filters_result=filters_result,
        filters_level=filters_level,
        filters_audit_types=filters_audit_types,
        filters_times=filters_times,
        search_key=search_key,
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
    page: int,
    page_size: int,
    sorts_time: str | Unset = UNSET,
    filters_result: int | Unset = UNSET,
    filters_level: str | Unset = UNSET,
    filters_audit_types: str | Unset = UNSET,
    filters_times: str | Unset = UNSET,
    search_key: str | Unset = UNSET,
) -> Response[Any]:
    """Get site audit log list

     Get audit logs in site audit page.<br/><br/>The interface requires one of the permissions: <br/>Site
    Log & Audit Log Manager View Only

    Args:
        omadac_id (str):
        site_id (str):
        page (int):
        page_size (int):
        sorts_time (str | Unset):
        filters_result (int | Unset):
        filters_level (str | Unset):
        filters_audit_types (str | Unset):
        filters_times (str | Unset):
        search_key (str | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        page=page,
        page_size=page_size,
        sorts_time=sorts_time,
        filters_result=filters_result,
        filters_level=filters_level,
        filters_audit_types=filters_audit_types,
        filters_times=filters_times,
        search_key=search_key,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
