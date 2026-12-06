from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.upload_certificate_body import UploadCertificateBody
from ...types import UNSET, Response, Unset


def _get_kwargs(
    omadac_id: str,
    *,
    body: UploadCertificateBody | Unset = UNSET,
    cer_name: str,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    params: dict[str, Any] = {}

    params["cerName"] = cer_name

    params = {k: v for k, v in params.items() if v is not UNSET and v is not None}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/openapi/v1/{omadac_id}/system/setting/certificate".format(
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
    body: UploadCertificateBody | Unset = UNSET,
    cer_name: str,
) -> Response[Any]:
    """Upload certificate

     Upload certificate, can not be used in MSP mode. Only support .pem, .pfx, .jks files. Certificate
    name should be the same as the file name.<br/><br/>The interface requires one of the permissions:
    <br/>Global Other Setting Modify

    Args:
        omadac_id (str):
        cer_name (str):
        body (UploadCertificateBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        body=body,
        cer_name=cer_name,
    )

    response = client.get_httpx_client().request(
        **kwargs,
    )

    return _build_response(client=client, response=response)


async def asyncio_detailed(
    omadac_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: UploadCertificateBody | Unset = UNSET,
    cer_name: str,
) -> Response[Any]:
    """Upload certificate

     Upload certificate, can not be used in MSP mode. Only support .pem, .pfx, .jks files. Certificate
    name should be the same as the file name.<br/><br/>The interface requires one of the permissions:
    <br/>Global Other Setting Modify

    Args:
        omadac_id (str):
        cer_name (str):
        body (UploadCertificateBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        body=body,
        cer_name=cer_name,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
