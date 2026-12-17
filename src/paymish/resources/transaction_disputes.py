from collections.abc import Mapping
from typing import Any, TypedDict, TypeGuard
from urllib.parse import quote

from ..client import HttpClient

TransactionDisputeId = str | int


class TransactionDisputeIdentifierObject(TypedDict, total=False):
    disputeId: TransactionDisputeId
    id: TransactionDisputeId


class TransactionDisputeRecord(TypedDict, total=False):
    id: TransactionDisputeId
    disputeId: TransactionDisputeId
    transactionRef: str
    reason: str
    status: str


def _is_valid_dispute_id(value: Any) -> TypeGuard[TransactionDisputeId]:
    """Return True if value is a non-None, non-bool, non-blank dispute ID."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, int)


def _resolve_dispute_id(
    dispute_id: TransactionDisputeId | TransactionDisputeIdentifierObject | Mapping[str, Any],
    error_message: str,
) -> TransactionDisputeId:
    """Extract and validate a dispute ID from a primitive or identifier mapping."""
    if isinstance(dispute_id, Mapping):
        raw_id = (
            dispute_id.get("disputeId")
            if dispute_id.get("disputeId") is not None
            else dispute_id.get("id")
        )
    else:
        raw_id = dispute_id

    if not _is_valid_dispute_id(raw_id):
        raise ValueError(error_message)

    return raw_id


class TransactionDisputes:
    """Transaction-level dispute endpoints for the Paymish API."""

    _DISPUTES_ENDPOINT = "/api/transaction-service/external/v1/disputes"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def _dispute_path(self, dispute_id: TransactionDisputeId) -> str:
        encoded_id = quote(str(dispute_id), safe="")
        return f"{self._DISPUTES_ENDPOINT}/{encoded_id}"

    def list_disputes(
        self,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve the list of transaction-level disputes.

        GET /api/transaction-service/external/v1/disputes
        """
        return self._client.request(
            "GET",
            self._DISPUTES_ENDPOINT,
            body=None,
            options=options,
        )

    def create_dispute(
        self,
        payload: Mapping[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a new transaction-level dispute.

        POST /api/transaction-service/external/v1/disputes
        """
        if payload is not None and not isinstance(payload, Mapping):
            raise ValueError(
                "Invalid payload: A valid payload object is required to create a dispute."
            )

        body = dict(payload) if isinstance(payload, Mapping) else {}
        return self._client.request(
            "POST",
            self._DISPUTES_ENDPOINT,
            body=body,
            options=options,
        )

    def get_dispute_by_id(
        self,
        dispute_id: TransactionDisputeId | TransactionDisputeIdentifierObject | Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a transaction-level dispute by its ID.

        GET /api/transaction-service/external/v1/disputes/{id}
        """
        resolved_id = _resolve_dispute_id(
            dispute_id,
            "Invalid parameter: 'disputeId' is required to retrieve dispute details.",
        )
        return self._client.request(
            "GET",
            self._dispute_path(resolved_id),
            body=None,
            options=options,
        )

    def update_dispute(
        self,
        dispute_id: TransactionDisputeId | TransactionDisputeIdentifierObject | Mapping[str, Any],
        payload: Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update an existing transaction-level dispute by its ID.

        PUT /api/transaction-service/external/v1/disputes/{id}
        """
        resolved_id = _resolve_dispute_id(
            dispute_id,
            "Invalid parameter: 'disputeId' is required to update a dispute.",
        )

        if not isinstance(payload, Mapping):
            raise ValueError(
                "Invalid payload: A valid payload object is required to update a dispute."
            )

        return self._client.request(
            "PUT",
            self._dispute_path(resolved_id),
            body=dict(payload),
            options=options,
        )
