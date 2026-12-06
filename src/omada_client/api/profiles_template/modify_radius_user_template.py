from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.create_radius_user_open_api_vo import CreateRadiusUserOpenApiVO
from ...types import Response


def _get_kwargs(
    omadac_id: str,
    site_template_id: str,
    user_id: str,
    *,
    body: CreateRadiusUserOpenApiVO,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "patch",
        "url": "/openapi/v1/{omadac_id}/sitetemplates/{site_template_id}/profiles/radius-server/users/{user_id}".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_template_id=quote(str(site_template_id), safe=""),
            user_id=quote(str(user_id), safe=""),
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
    site_template_id: str,
    user_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: CreateRadiusUserOpenApiVO,
) -> Response[Any]:
    """Modify an exist Build-in RADIUS profile user template

     Get Build-in RADIUS profile user template list of the site with the given omadacId and siteId. Cloud
    Based Controller does not support built-in radius function, you cannot call this interface through
    openAPI on Cloud Based Controller.<br/><br/>The interface requires one of the permissions:
    <br/>Global Site Template Manager Modify<br/><br/>The possible error code for the interface in the
    returned body is one of the following error codes (non generic error codes): <br/>-34024  -  The
    RADIUS user name already exists.<br/>-34026  -  The RADIUS user does not exist.<br/>-34030  -  The
    RADIUS user name exists in other sites. Please contact the administrator if necessary.

    Args:
        omadac_id (str):
        site_template_id (str):
        user_id (str):
        body (CreateRadiusUserOpenApiVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_template_id=site_template_id,
        user_id=user_id,
        body=body,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_template_id: str,
    user_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: CreateRadiusUserOpenApiVO,
) -> Response[Any]:
    """Modify an exist Build-in RADIUS profile user template

     Get Build-in RADIUS profile user template list of the site with the given omadacId and siteId. Cloud
    Based Controller does not support built-in radius function, you cannot call this interface through
    openAPI on Cloud Based Controller.<br/><br/>The interface requires one of the permissions:
    <br/>Global Site Template Manager Modify<br/><br/>The possible error code for the interface in the
    returned body is one of the following error codes (non generic error codes): <br/>-34024  -  The
    RADIUS user name already exists.<br/>-34026  -  The RADIUS user does not exist.<br/>-34030  -  The
    RADIUS user name exists in other sites. Please contact the administrator if necessary.

    Args:
        omadac_id (str):
        site_template_id (str):
        user_id (str):
        body (CreateRadiusUserOpenApiVO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_template_id=site_template_id,
        user_id=user_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
