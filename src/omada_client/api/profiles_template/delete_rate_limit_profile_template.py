from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_template_id: str,
    profile_id: str,
) -> dict[str, Any]:

    _kwargs: dict[str, Any] = {
        "method": "delete",
        "url": "/openapi/v1/{omadac_id}/sitetemplates/{site_template_id}/rate-limit-profile/{profile_id}".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_template_id=quote(str(site_template_id), safe=""),
            profile_id=quote(str(profile_id), safe=""),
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
    site_template_id: str,
    profile_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any]:
    """Delete rate limit profile template

     Delete rate limit profile template<br/><br/>The interface requires one of the permissions:
    <br/>Global Site Template Manager Modify<br/><br/>The possible error code for the interface in the
    returned body is one of the following error codes (non generic error codes): <br/>-33732  -  The
    Rate Limit profile does not exist.<br/>-33736  -  The default Rate Limit profile cannot be
    deleted.<br/>-33737  -  Failed to delete the Rate Limit profile because the profile is used by
    Voucher Code %code%.<br/>-33739  -  Failed to delete the Rate Limit profile because the profile is
    used by Local User Account %username%.<br/>-33740  -  Failed to delete the Rate Limit profile
    because the profile is used by the client %MACAddress%.

    Args:
        omadac_id (str):
        site_template_id (str):
        profile_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_template_id=site_template_id,
        profile_id=profile_id,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_template_id: str,
    profile_id: str,
    *,
    client: AuthenticatedClient | Client,
) -> Response[Any]:
    """Delete rate limit profile template

     Delete rate limit profile template<br/><br/>The interface requires one of the permissions:
    <br/>Global Site Template Manager Modify<br/><br/>The possible error code for the interface in the
    returned body is one of the following error codes (non generic error codes): <br/>-33732  -  The
    Rate Limit profile does not exist.<br/>-33736  -  The default Rate Limit profile cannot be
    deleted.<br/>-33737  -  Failed to delete the Rate Limit profile because the profile is used by
    Voucher Code %code%.<br/>-33739  -  Failed to delete the Rate Limit profile because the profile is
    used by Local User Account %username%.<br/>-33740  -  Failed to delete the Rate Limit profile
    because the profile is used by the client %MACAddress%.

    Args:
        omadac_id (str):
        site_template_id (str):
        profile_id (str):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_template_id=site_template_id,
        profile_id=profile_id,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
