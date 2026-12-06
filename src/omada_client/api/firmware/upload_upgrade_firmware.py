from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.upload_upgrade_firmware_body import UploadUpgradeFirmwareBody
from ...types import UNSET, Response, Unset


def _get_kwargs(
    omadac_id: str,
    *,
    body: UploadUpgradeFirmwareBody | Unset = UNSET,
    description: str,
    show_model: str,
    compound_model: str,
    target_enable: bool,
    target_sites: str | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    params: dict[str, Any] = {}

    params["description"] = description

    params["showModel"] = show_model

    params["compoundModel"] = compound_model

    params["targetEnable"] = target_enable

    params["targetSites"] = target_sites

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/openapi/v1/{omadac_id}/files/upgrade/firmware".format(
            omadac_id=quote(str(omadac_id), safe=""),
        ),
        "params": params,
    }

    if not isinstance(body, Unset):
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
    *,
    client: AuthenticatedClient | Client,
    body: UploadUpgradeFirmwareBody | Unset = UNSET,
    description: str,
    show_model: str,
    compound_model: str,
    target_enable: bool,
    target_sites: str | Unset = UNSET,
) -> Response[Any]:
    """Upload upgrade firmware

     Upload upgrade firmware<br/><br/>The interface requires one of the permissions: <br/>Site Manual
    Firmware Upgrade Modify<br/><br/>The possible error code for the interface in the returned body is
    one of the following error codes (non generic error codes): <br/>-30402  -  Failed to upload the
    firmware file for upgrade.<br/>-39022  -  This file size is too large.<br/>-39027  -  Invalid
    upgrade file.

    Args:
        omadac_id (str):
        description (str):
        show_model (str):
        compound_model (str):
        target_enable (bool):
        target_sites (str | Unset):
        body (UploadUpgradeFirmwareBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        body=body,
        description=description,
        show_model=show_model,
        compound_model=compound_model,
        target_enable=target_enable,
        target_sites=target_sites,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: UploadUpgradeFirmwareBody | Unset = UNSET,
    description: str,
    show_model: str,
    compound_model: str,
    target_enable: bool,
    target_sites: str | Unset = UNSET,
) -> Response[Any]:
    """Upload upgrade firmware

     Upload upgrade firmware<br/><br/>The interface requires one of the permissions: <br/>Site Manual
    Firmware Upgrade Modify<br/><br/>The possible error code for the interface in the returned body is
    one of the following error codes (non generic error codes): <br/>-30402  -  Failed to upload the
    firmware file for upgrade.<br/>-39022  -  This file size is too large.<br/>-39027  -  Invalid
    upgrade file.

    Args:
        omadac_id (str):
        description (str):
        show_model (str):
        compound_model (str):
        target_enable (bool):
        target_sites (str | Unset):
        body (UploadUpgradeFirmwareBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        body=body,
        description=description,
        show_model=show_model,
        compound_model=compound_model,
        target_enable=target_enable,
        target_sites=target_sites,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
