from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from ... import errors
from ...client import AuthenticatedClient, Client
from ...models.import_telephone_number_list_from_file_body import (
    ImportTelephoneNumberListFromFileBody,
)
from ...types import UNSET, Response, Unset


def _get_kwargs(
    omadac_id: str,
    site_id: str,
    *,
    body: ImportTelephoneNumberListFromFileBody | Unset = UNSET,
) -> dict[str, Any]:
    headers: dict[str, Any] = {}

    _kwargs: dict[str, Any] = {
        "method": "post",
        "url": "/openapi/v1/{omadac_id}/sites/{site_id}/setting/voip/voip-devices/telephone-number/import".format(
            omadac_id=quote(str(omadac_id), safe=""),
            site_id=quote(str(site_id), safe=""),
        ),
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
    site_id: str,
    *,
    client: AuthenticatedClient | Client,
    body: ImportTelephoneNumberListFromFileBody | Unset = UNSET,
) -> Response[Any]:
    """Import telephone number list from file

     Import telephone number list from existed file.<br/><br/>The interface requires one of the
    permissions: <br/>Site Settings Manager Modify<br/>Device Config Page Modify<br/><br/>The possible
    error code for the interface in the returned body is one of the following error codes (non generic
    error codes): <br/>-33004  -  Operation failed because other operations (site copying, restoring,
    template synchronizing, etc.) are being performed on this site. Please wait and try again
    later.<br/>-33712  -  This file is empty.<br/>-33713  -  Failed to process the files.<br/>-34528  -
    Invalid user file format due to number of delimiters. Please check the file and import
    again.<br/>-34533  -  The uploaded file contains wrong-format content. Please download the error
    messages, modify your file as required and re-upload it.<br/>-34544  -  The format of the import
    file must be csv.<br/>-35630  -  Import succeeded. Some existing phone number configurations have
    been updated to the configurations in the CSV file.

    Args:
        omadac_id (str):
        site_id (str):
        body (ImportTelephoneNumberListFromFileBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        body=body,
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
    body: ImportTelephoneNumberListFromFileBody | Unset = UNSET,
) -> Response[Any]:
    """Import telephone number list from file

     Import telephone number list from existed file.<br/><br/>The interface requires one of the
    permissions: <br/>Site Settings Manager Modify<br/>Device Config Page Modify<br/><br/>The possible
    error code for the interface in the returned body is one of the following error codes (non generic
    error codes): <br/>-33004  -  Operation failed because other operations (site copying, restoring,
    template synchronizing, etc.) are being performed on this site. Please wait and try again
    later.<br/>-33712  -  This file is empty.<br/>-33713  -  Failed to process the files.<br/>-34528  -
    Invalid user file format due to number of delimiters. Please check the file and import
    again.<br/>-34533  -  The uploaded file contains wrong-format content. Please download the error
    messages, modify your file as required and re-upload it.<br/>-34544  -  The format of the import
    file must be csv.<br/>-35630  -  Import succeeded. Some existing phone number configurations have
    been updated to the configurations in the CSV file.

    Args:
        omadac_id (str):
        site_id (str):
        body (ImportTelephoneNumberListFromFileBody | Unset):

    Raises:
        errors.UnexpectedStatus: If the server returns an undocumented status code and Client.raise_on_unexpected_status is True.
        httpx2.TimeoutException: If the request takes longer than Client.timeout.

    Returns:
        Response[Any]
    """

    kwargs = _get_kwargs(
        omadac_id=omadac_id,
        site_id=site_id,
        body=body,
    )

    response = await client.get_async_httpx_client().request(**kwargs)

    return _build_response(client=client, response=response)
