from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.move_to_customer_vo import MoveToCustomerVO
from ...types import Response


def _get_kwargs(
    msp_id: str,
    customer_id: str,
    site_id: str,
    *,
    body: MoveToCustomerVO,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/openapi/v1/msp/{msp_id}/customers/{customer_id}/sites/{site_id}/cmd/olts/move".format(
            msp_id=quote(str(msp_id), safe=""),
            customer_id=quote(str(customer_id), safe=""),
            site_id=quote(str(site_id), safe=""),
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
    msp_id: str,
    customer_id: str,
    site_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: MoveToCustomerVO,
) -> Response[Any]:
    """Move OLT to another customer(MSP mode)

     Move OLT to another customer(MSP mode)<br/><br/>The interface requires one of the permissions:
    <br/>MSP Device Manager Modify<br/><br/>The possible error code for the interface in the returned
    body is one of the following error codes (non generic error codes): <br/>-30028  -  Operation failed
    because other operations (backuping, site copying, customer copying, etc.) are being performed on
    this organization. Please wait and try again later.<br/>-33000  -  This site does not
    exist.<br/>-39050  -  This device does not exist.<br/>-39051  -  Operation failed. Please try again
    later.

    Args:
        msp_id (str):
        customer_id (str):
        site_id (str):
        body (MoveToCustomerVO):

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
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    msp_id: str,
    customer_id: str,
    site_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: MoveToCustomerVO,
) -> Response[Any]:
    """Move OLT to another customer(MSP mode)

     Move OLT to another customer(MSP mode)<br/><br/>The interface requires one of the permissions:
    <br/>MSP Device Manager Modify<br/><br/>The possible error code for the interface in the returned
    body is one of the following error codes (non generic error codes): <br/>-30028  -  Operation failed
    because other operations (backuping, site copying, customer copying, etc.) are being performed on
    this organization. Please wait and try again later.<br/>-33000  -  This site does not
    exist.<br/>-39050  -  This device does not exist.<br/>-39051  -  Operation failed. Please try again
    later.

    Args:
        msp_id (str):
        customer_id (str):
        site_id (str):
        body (MoveToCustomerVO):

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
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
