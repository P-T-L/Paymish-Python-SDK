from collections.abc import Mapping
from typing import Any, TypedDict, TypeGuard
from urllib.parse import quote, urlencode

from ..client import HttpClient

TransactionId = int | str


class TransactionQueryParams(TypedDict, total=False):
    businessId: TransactionId
    from_: str
    to: str
    status: str


class TransactionRecord(TypedDict, total=False):
    id: TransactionId
    reference: str
    businessId: TransactionId
    amount: int | float
    status: str
    channel: str


class TransactionStatistics(TypedDict, total=False):
    totalCount: int
    totalAmount: int | float


class PayPlusBankItem(TypedDict, total=False):
    code: str
    name: str


def _is_valid_transaction_id(value: Any) -> TypeGuard[TransactionId]:
    """Return True if value is a non-None, non-bool, non-blank transaction ID."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, int)


def _encode_query(
    params: Mapping[str, Any] | None,
    key_aliases: Mapping[str, str] | None = None,
) -> str:
    """Serialize non-None, non-empty query parameters."""
    if not isinstance(params, Mapping) or not params:
        return ""

    aliases = key_aliases or {}
    query_pairs: list[tuple[str, str]] = []

    for key, value in params.items():
        if value is None or value == "":
            continue
        wire_key = aliases.get(key, key)
        if isinstance(value, bool):
            query_pairs.append((wire_key, "true" if value else "false"))
        else:
            query_pairs.append((wire_key, str(value)))

    return urlencode(query_pairs)


class Transactions:
    """Transaction verification, statistics, CSV export, and lookup endpoints."""

    _BASE_TX_ENDPOINT = "/api/transaction-service/external/v1"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def _query_endpoint(
        self,
        path: str,
        params: Mapping[str, Any] | None = None,
    ) -> str:
        base = f"{self._BASE_TX_ENDPOINT}/{path.lstrip('/')}"
        query_string = _encode_query(params, key_aliases={"from_": "from"})
        return f"{base}?{query_string}" if query_string else base

    def verify_transaction(
        self,
        reference: str,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Verify a transaction by its reference.

        GET /api/transaction-service/external/v1/verify/{reference}
        """
        if not isinstance(reference, str) or not reference.strip():
            raise ValueError(
                "Invalid parameter: 'reference' is required as a non-empty string to verify a "
                "transaction."
            )

        encoded_ref = quote(reference.strip(), safe="")
        endpoint = f"{self._BASE_TX_ENDPOINT}/verify/{encoded_ref}"
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_transaction_statistics(
        self,
        params: TransactionQueryParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve transaction statistics.

        GET /api/transaction-service/external/v1/listStatistics
        """
        endpoint = self._query_endpoint("listStatistics", params)
        return self._client.request("GET", endpoint, body=None, options=options)

    def export_transactions_csv(
        self,
        params: TransactionQueryParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Export transactions as a CSV list.

        GET /api/transaction-service/external/v1/csv-list
        """
        endpoint = self._query_endpoint("csv-list", params)
        return self._client.request("GET", endpoint, body=None, options=options)

    def list_pay_plus_banks(
        self,
        params: TransactionQueryParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """List PayPlus banks.

        GET /api/transaction-service/external/v1/bank-list-payplus
        """
        endpoint = self._query_endpoint("bank-list-payplus", params)
        return self._client.request("GET", endpoint, body=None, options=options)

    def fetch_transaction(
        self,
        tx_id: TransactionId,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Fetch a transaction by its ID.

        GET /api/transaction-service/external/v1/fetch/{id}
        """
        if not _is_valid_transaction_id(tx_id):
            raise ValueError("Invalid parameter: 'id' is required to fetch a transaction.")

        encoded_id = quote(str(tx_id).strip(), safe="")
        endpoint = f"{self._BASE_TX_ENDPOINT}/fetch/{encoded_id}"
        return self._client.request("GET", endpoint, body=None, options=options)
