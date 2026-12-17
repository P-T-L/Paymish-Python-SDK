from collections.abc import Mapping
from typing import Any, TypedDict
from urllib.parse import urlencode

from ..client import HttpClient

EntityId = int | str


class TransfersListParams(TypedDict, total=False):
    businessId: EntityId
    page: int
    limit: int
    status: str
    transferReference: str


class TransferSummaryRecord(TypedDict, total=False):
    id: EntityId
    transferCode: str
    transferReference: str
    amount: int | float
    status: str


class TransferRecipientRecord(TypedDict, total=False):
    id: EntityId
    recipientCode: str
    name: str
    accountNumber: str
    bankCode: str
    bankName: str


def _encode_query(params: Mapping[str, Any] | None) -> str:
    """Serialize non-None, non-empty query parameters."""
    if not isinstance(params, Mapping) or not params:
        return ""

    query_pairs: list[tuple[str, str]] = []
    for key, value in params.items():
        if value is None or value == "":
            continue
        if isinstance(value, bool):
            query_pairs.append((key, "true" if value else "false"))
        else:
            query_pairs.append((key, str(value)))

    return urlencode(query_pairs)


class Transfers:
    """Transfer and recipient listing endpoints for the Paymish API."""

    _GET_TRANSFER_LIST_ENDPOINT = "/api/transaction-service/external/v1/get-transfer-list"
    _GET_RECIPIENT_LIST_ENDPOINT = "/api/transaction-service/external/v1/get-recipient-list"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def _get_with_query(
        self,
        endpoint: str,
        params: Mapping[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Shared helper for GET endpoints with optional query parameters."""
        query_string = _encode_query(params)
        url = f"{endpoint}?{query_string}" if query_string else endpoint
        return self._client.request("GET", url, body=None, options=options)

    def list_transfers(
        self,
        params: TransfersListParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a list of transfers.

        GET /api/transaction-service/external/v1/get-transfer-list
        """
        return self._get_with_query(
            self._GET_TRANSFER_LIST_ENDPOINT,
            params=params,
            options=options,
        )

    def list_recipients(
        self,
        params: TransfersListParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a list of recipients.

        GET /api/transaction-service/external/v1/get-recipient-list
        """
        return self._get_with_query(
            self._GET_RECIPIENT_LIST_ENDPOINT,
            params=params,
            options=options,
        )
