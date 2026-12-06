from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.gem_mapping_list_query_dto import GemMappingListQueryDTO
from ...types import UNSET, Response


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    device_mac: str,
    line_profile_id: str,
    *,
    query_param: GemMappingListQueryDTO,
) -> dict[str, Any]:

    params: dict[str, Any] = {}

    json_query_param = query_param.to_dict()
    params.update(json_query_param)

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "get",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/olts/{device_mac}/pon/profile/line/{line_profile_id}/gem-mappings/list".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
            device_mac=quote(str(device_mac), safe=""),
            line_profile_id=quote(str(line_profile_id), safe=""),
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
    device_mac: str,
    line_profile_id: str,
    *,
    client: AuthenticatedClient | Client,
    query_param: GemMappingListQueryDTO,
) -> Response[Any]:
    """Get gem mapping list

     Get gem mapping list<br/><br/>The interface requires one of the permissions: <br/>Site Device
    Manager View Only<br/><br/>The possible error code for the interface in the returned body is one of
    the following error codes (non generic error codes): <br/>-45000  -  This OLT does not
    exist.<br/>-45001  -  The OLT is offline. Please reconnect<br/>-45002  -  OLT upgrading... Cannot
    manage the device now.<br/>-45003  -  OLT rebooting... Cannot manage the device now.

    Args:
        omadac_id (str):
        site_id (str):
        device_mac (str):
        line_profile_id (str):
        query_param (GemMappingListQueryDTO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        device_mac=device_mac,
        line_profile_id=line_profile_id,
        query_param=query_param,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    site_id: str,
    device_mac: str,
    line_profile_id: str,
    *,
    client: AuthenticatedClient | Client,
    query_param: GemMappingListQueryDTO,
) -> Response[Any]:
    """Get gem mapping list

     Get gem mapping list<br/><br/>The interface requires one of the permissions: <br/>Site Device
    Manager View Only<br/><br/>The possible error code for the interface in the returned body is one of
    the following error codes (non generic error codes): <br/>-45000  -  This OLT does not
    exist.<br/>-45001  -  The OLT is offline. Please reconnect<br/>-45002  -  OLT upgrading... Cannot
    manage the device now.<br/>-45003  -  OLT rebooting... Cannot manage the device now.

    Args:
        omadac_id (str):
        site_id (str):
        device_mac (str):
        line_profile_id (str):
        query_param (GemMappingListQueryDTO):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        device_mac=device_mac,
        line_profile_id=line_profile_id,
        query_param=query_param,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
