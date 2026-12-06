from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...types import Response


def _get_kwargs(
    msp_id: str,
    customer_id: str,
    site_id: str,
    stack_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/openapi/v1/msp/{msp_id}/customers/{customer_id}/sites/{site_id}/stack/{stack_id}".format(
            msp_id=quote(str(msp_id), safe=""),
            customer_id=quote(str(customer_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            stack_id=quote(str(stack_id), safe=""),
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
    msp_id: str,
    customer_id: str,
    site_id: str,
    stack_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any]:
    """Get msp stack detail

     Get msp stack detail.<br/><br/>The interface requires one of the permissions: <br/>MSP Device
    Manager View Only<br/><br/>The possible error code for the interface in the returned body is one of
    the following error codes (non generic error codes): <br/>-40200  -  This switch stack is not
    existed.

    Args:
        msp_id (str):
        customer_id (str):
        site_id (str):
        stack_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        msp_id=msp_id,
        customer_id=customer_id,
        site_id=site_id,
        stack_id=stack_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    msp_id: str,
    customer_id: str,
    site_id: str,
    stack_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any]:
    """Get msp stack detail

     Get msp stack detail.<br/><br/>The interface requires one of the permissions: <br/>MSP Device
    Manager View Only<br/><br/>The possible error code for the interface in the returned body is one of
    the following error codes (non generic error codes): <br/>-40200  -  This switch stack is not
    existed.

    Args:
        msp_id (str):
        customer_id (str):
        site_id (str):
        stack_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        msp_id=msp_id,
        customer_id=customer_id,
        site_id=site_id,
        stack_id=stack_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
