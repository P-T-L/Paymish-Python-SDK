from collections.abc import Mapping
from typing import Any, NotRequired, TypedDict, TypeGuard
from urllib.parse import urlencode

from ..client import HttpClient

EntityId = int | str


class TransferBankItem(TypedDict, total=False):
    code: str
    bankCode: str
    name: str
    bankName: str


class CreateSingleTransferPayload(TypedDict):
    amount: int | float
    bankCode: str
    accountNumber: str
    accountName: str
    emailAddress: str
    transferReference: str
    bankName: NotRequired[str]
    transferNote: NotRequired[str]


class GetTransferListParams(TypedDict):
    businessId: EntityId
    limit: int
    page: int
    transferReference: NotRequired[str]
    status: NotRequired[str]


class GetTransferBalanceParams(TypedDict):
    businessId: EntityId


class GetTransferDetailsParams(TypedDict):
    transferCode: str


class BulkTransferItem(TypedDict):
    amount: int | float
    bankCode: str
    accountNumber: str
    accountName: NotRequired[str]
    emailAddress: NotRequired[str]
    transferNote: NotRequired[str]
    transferReference: NotRequired[str]


class SubmitBulkTransferPayload(TypedDict):
    debitBankCode: str
    debitAccountNumber: str
    data: list[BulkTransferItem | dict[str, Any]]


class TransferRecord(TypedDict, total=False):
    id: EntityId
    transferCode: str
    transferReference: str
    amount: int | float
    bankCode: str
    bankName: str
    accountNumber: str
    accountName: str
    status: str


class TransferBalanceData(TypedDict, total=False):
    businessId: EntityId
    balance: int | float
    currency: str


def _is_valid_entity_id(value: Any) -> TypeGuard[EntityId]:
    """Return True if value is a non-None, non-bool, non-blank entity identifier."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, int)


def _is_valid_number(value: Any) -> bool:
    """Return True if value is an int or float (excluding bool)."""
    return not isinstance(value, bool) and isinstance(value, (int, float))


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


class Transfer:
    """Single transfer, bulk transfer, balance, and transfer lookup endpoints."""

    _BASE_TRANSFER_ENDPOINT = "/api/transaction-service/external/v1/transfer"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def _transfer_url(self, path: str, params: Mapping[str, Any] | None = None) -> str:
        base = f"{self._BASE_TRANSFER_ENDPOINT}/{path.lstrip('/')}"
        query_string = _encode_query(params)
        return f"{base}?{query_string}" if query_string else base

    def get_all_banks(
        self,
        params: Mapping[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve the list of banks for transfers.

        GET /api/transaction-service/external/v1/transfer/all-banks
        """
        endpoint = self._transfer_url("all-banks", params)
        return self._client.request("GET", endpoint, body=None, options=options)

    def create_single_transfer(
        self,
        payload: CreateSingleTransferPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Initiate a single transfer to a user.

        POST /api/transaction-service/external/v1/transfer/create-single-transfer
        """
        if (
            not isinstance(payload, Mapping)
            or not _is_valid_number(payload.get("amount"))
            or not payload.get("bankCode")
            or not payload.get("accountNumber")
            or not payload.get("accountName")
            or not payload.get("emailAddress")
            or not payload.get("transferReference")
        ):
            raise ValueError(
                "Invalid payload: 'amount', 'bankCode', 'accountNumber', 'accountName', "
                "'emailAddress', and 'transferReference' are required to create a single transfer."
            )

        return self._client.request(
            "POST",
            self._transfer_url("create-single-transfer"),
            body=dict(payload),
            options=options,
        )

    def get_transfer_list(
        self,
        params: GetTransferListParams | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of transfers with required and optional query filters.

        GET /api/transaction-service/external/v1/transfer/get-transfer-list
        """
        if (
            not isinstance(params, Mapping)
            or not _is_valid_entity_id(params.get("businessId"))
            or not _is_valid_number(params.get("limit"))
            or not _is_valid_number(params.get("page"))
        ):
            raise ValueError(
                "Invalid parameters: 'businessId', 'limit', and 'page' are required to retrieve "
                "the transfer list."
            )

        endpoint = self._transfer_url("get-transfer-list", params)
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_balance(
        self,
        params: GetTransferBalanceParams | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve the transfer balance for a business.

        GET /api/transaction-service/external/v1/transfer/balance
        """
        if not isinstance(params, Mapping) or not _is_valid_entity_id(params.get("businessId")):
            raise ValueError(
                "Invalid parameters: 'businessId' is required to retrieve the balance."
            )

        endpoint = self._transfer_url("balance", params)
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_transfer_details(
        self,
        params: GetTransferDetailsParams | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve transfer details.

        GET /api/transaction-service/external/v1/transfer/transfer-details
        """
        if not isinstance(params, Mapping) or not params.get("transferCode"):
            raise ValueError(
                "Invalid parameters: 'transferCode' is required to retrieve transfer details."
            )

        endpoint = self._transfer_url("transfer-details", params)
        return self._client.request("GET", endpoint, body=None, options=options)

    def submit_bulk_transfer(
        self,
        payload: SubmitBulkTransferPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Submit a bulk transfer.

        POST /api/transaction-service/external/v1/transfer/submit-bulk-transfer
        """
        bulk_items = payload.get("data") if isinstance(payload, Mapping) else None
        if (
            not isinstance(payload, Mapping)
            or not payload.get("debitBankCode")
            or not payload.get("debitAccountNumber")
            or not isinstance(bulk_items, list)
        ):
            raise ValueError(
                "Invalid payload: 'debitBankCode', 'debitAccountNumber', and 'data' (array) are "
                "required to submit a bulk transfer."
            )

        return self._client.request(
            "POST",
            self._transfer_url("submit-bulk-transfer"),
            body=dict(payload),
            options=options,
        )
