from collections.abc import Mapping
from typing import Any, NotRequired, TypedDict
from urllib.parse import urlencode

from ..client import HttpClient

RecipientId = str | int


class GetRecipientListParams(TypedDict):
    businessId: RecipientId
    limit: int
    page: int
    status: NotRequired[bool]
    searchRecipientAccountName: NotRequired[str]


class RecipientCodeObject(TypedDict, total=False):
    recipientCode: str


class RecipientIdObject(TypedDict, total=False):
    recipientId: RecipientId


class BlacklistRecipientPayload(TypedDict):
    recipientId: RecipientId
    isBlackListed: bool


class RecipientRecord(TypedDict, total=False):
    id: RecipientId
    recipientId: RecipientId
    recipientCode: str
    businessId: RecipientId
    accountName: str
    accountNumber: str
    bankCode: str
    bankName: str
    status: bool
    isBlackListed: bool


def _is_valid_recipient_id(value: Any) -> bool:
    """Return True if value is a non-None, non-bool, non-blank recipient ID."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, int)


def _is_valid_number(value: Any) -> bool:
    """Return True if value is an int or float (excluding bool)."""
    return not isinstance(value, bool) and isinstance(value, (int, float))


class Recipients:
    """Transfer recipient management endpoints for the Paymish API."""

    _GET_RECIPIENT_LIST_ENDPOINT = (
        "/api/transaction-service/external/v1/transfer/get-recipient-list"
    )
    _GET_RECIPIENT_DETAILS_ENDPOINT = (
        "/api/transaction-service/external/v1/transfer/get-recipient-details"
    )
    _DELETE_RECIPIENT_ENDPOINT = "/api/transaction-service/external/v1/transfer/recipient"
    _BLACKLIST_RECIPIENT_ENDPOINT = (
        "/api/transaction-service/external/v1/transfer/blacklist-recipient"
    )

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def get_recipient_list(
        self,
        params: GetRecipientListParams | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of transfer recipients for a business.

        GET /api/transaction-service/external/v1/transfer/get-recipient-list
        """
        if (
            not isinstance(params, Mapping)
            or not _is_valid_recipient_id(params.get("businessId"))
            or not _is_valid_number(params.get("limit"))
            or not _is_valid_number(params.get("page"))
        ):
            raise ValueError(
                "Invalid parameters: 'businessId', 'limit', and 'page' are required to retrieve "
                "the recipient list."
            )

        query_pairs: list[tuple[str, str]] = [
            ("businessId", str(params["businessId"])),
            ("limit", str(params["limit"])),
            ("page", str(params["page"])),
        ]

        status = params.get("status")
        if status is not None:
            if isinstance(status, bool):
                query_pairs.append(("status", "true" if status else "false"))
            else:
                query_pairs.append(("status", str(status)))

        search_name = params.get("searchRecipientAccountName")
        if search_name is not None and str(search_name) != "":
            query_pairs.append(("searchRecipientAccountName", str(search_name)))

        endpoint = f"{self._GET_RECIPIENT_LIST_ENDPOINT}?{urlencode(query_pairs)}"
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_recipient_details(
        self,
        identifier: str | RecipientCodeObject | Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve details for a specific recipient by recipient code.

        GET /api/transaction-service/external/v1/transfer/get-recipient-details
        """
        if isinstance(identifier, Mapping):
            raw_code = identifier.get("recipientCode")
        else:
            raw_code = identifier

        if not isinstance(raw_code, str) or not raw_code.strip():
            raise ValueError(
                "Invalid parameter: 'recipientCode' is required to retrieve recipient details."
            )

        query_string = urlencode({"recipientCode": raw_code.strip()})
        endpoint = f"{self._GET_RECIPIENT_DETAILS_ENDPOINT}?{query_string}"
        return self._client.request("GET", endpoint, body=None, options=options)

    def delete_recipient(
        self,
        identifier: RecipientId | RecipientIdObject | Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Delete a transfer recipient by recipient ID.

        DELETE /api/transaction-service/external/v1/transfer/recipient
        """
        if isinstance(identifier, Mapping):
            raw_id = identifier.get("recipientId")
        else:
            raw_id = identifier

        if not _is_valid_recipient_id(raw_id):
            raise ValueError("Invalid parameter: 'recipientId' is required to delete a recipient.")

        query_string = urlencode({"recipientId": str(raw_id)})
        endpoint = f"{self._DELETE_RECIPIENT_ENDPOINT}?{query_string}"
        return self._client.request("DELETE", endpoint, body=None, options=options)

    def blacklist_recipient(
        self,
        payload: BlacklistRecipientPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Blacklist or unblacklist a transfer recipient.

        POST /api/transaction-service/external/v1/transfer/blacklist-recipient
        """
        if (
            not isinstance(payload, Mapping)
            or not _is_valid_recipient_id(payload.get("recipientId"))
            or not isinstance(payload.get("isBlackListed"), bool)
        ):
            raise ValueError("Invalid payload: 'recipientId' and 'isBlackListed' are required.")

        request_payload: dict[str, Any] = {
            "recipientId": payload["recipientId"],
            "isBlackListed": payload["isBlackListed"],
        }
        return self._client.request(
            "POST",
            self._BLACKLIST_RECIPIENT_ENDPOINT,
            body=request_payload,
            options=options,
        )
