from collections.abc import Mapping
from typing import Any, TypedDict
from urllib.parse import quote, urlencode

from ..client import HttpClient


class ListSettlementsParams(TypedDict, total=False):
    page: int
    limit: int
    status: str
    from_: str
    to: str


class SettlementReferenceObject(TypedDict, total=False):
    reference: str


class ListSettlementTransactionsParams(TypedDict, total=False):
    page: int
    limit: int


class SettlementRecord(TypedDict, total=False):
    id: str | int
    reference: str
    status: str
    amount: int | float
    settlementDate: str


class SettlementTransactionRecord(TypedDict, total=False):
    id: str | int
    reference: str
    settlementReference: str
    amount: int | float
    status: str


def _encode_query(
    params: Mapping[str, Any] | None,
    allowed_keys: tuple[str, ...],
    key_aliases: Mapping[str, str] | None = None,
) -> str:
    """Serialize allowed non-None, non-empty query parameters."""
    if not isinstance(params, Mapping) or not params:
        return ""

    aliases = key_aliases or {}
    query_pairs: list[tuple[str, str]] = []

    for key in allowed_keys:
        if key not in params:
            continue
        value = params[key]
        if value is None or value == "":
            continue
        wire_key = aliases.get(key, key)
        if isinstance(value, bool):
            query_pairs.append((wire_key, "true" if value else "false"))
        else:
            query_pairs.append((wire_key, str(value)))

    return urlencode(query_pairs)


def _resolve_settlement_reference(
    reference: str | SettlementReferenceObject | Mapping[str, Any],
) -> str:
    """Extract and validate a non-empty settlement reference for path interpolation."""
    if isinstance(reference, Mapping):
        raw_ref = reference.get("reference")
    else:
        raw_ref = reference

    if not isinstance(raw_ref, str) or not raw_ref.strip():
        raise ValueError(
            "Invalid parameter: 'reference' is required to list settlement transactions."
        )

    return raw_ref.strip()


class Settlements:
    """Settlement and settlement transaction endpoints for the Paymish API."""

    _SETTLEMENTS_ENDPOINT = "/api/transaction-service/external/v1/settlements"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def list_settlements(
        self,
        params: ListSettlementsParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a list of settlements with optional filtering and pagination.

        GET /api/transaction-service/external/v1/settlements
        """
        query_string = _encode_query(
            params,
            allowed_keys=("page", "limit", "status", "from_", "from", "to"),
            key_aliases={"from_": "from"},
        )
        endpoint = (
            f"{self._SETTLEMENTS_ENDPOINT}?{query_string}"
            if query_string
            else self._SETTLEMENTS_ENDPOINT
        )
        return self._client.request("GET", endpoint, body=None, options=options)

    def list_settlement_transactions(
        self,
        reference: str | SettlementReferenceObject | Mapping[str, Any],
        params: ListSettlementTransactionsParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a list of transactions for a specific settlement reference.

        GET /api/transaction-service/external/v1/settlements/{reference}/transactions
        """
        resolved_ref = _resolve_settlement_reference(reference)
        encoded_ref = quote(resolved_ref, safe="")

        query_string = _encode_query(params, allowed_keys=("page", "limit"))
        base_path = f"{self._SETTLEMENTS_ENDPOINT}/{encoded_ref}/transactions"
        endpoint = f"{base_path}?{query_string}" if query_string else base_path

        return self._client.request("GET", endpoint, body=None, options=options)
