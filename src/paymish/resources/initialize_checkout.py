from typing import Any, NotRequired, TypedDict

from ..client import HttpClient


class InitializeTransactionPayload(TypedDict):
    email: str
    amount: str | int | float


class InitializeDvaPayload(TypedDict):
    email: str
    amount: str | int | float
    reference: NotRequired[str]


class InitializedCheckoutData(TypedDict, total=False):
    authorization_url: str
    access_code: str
    reference: str
    account_number: str
    account_name: str
    bank_name: str
    amount: str | int | float


def _validate_checkout_payload(payload: Any, context_label: str) -> None:
    """Validate that a checkout payload is a mapping with non-empty email and non-None amount."""
    if not isinstance(payload, dict) or not payload.get("email") or payload.get("amount") is None:
        raise ValueError(
            f"Invalid payload: 'email' and 'amount' are required to initialize {context_label}."
        )


class InitializeCheckout:
    """Checkout initialization endpoints for the Paymish API."""

    _INITIALIZE_TRANSACTION_ENDPOINT = "/api/transaction-service/external/v1/transaction-initialize"
    _INITIALIZE_DVA_ENDPOINT = "/api/transaction-service/external/v1/transaction-initialize/dva"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def initialize_transaction(
        self,
        payload: InitializeTransactionPayload,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Initialize a transaction.

        POST /api/transaction-service/external/v1/transaction-initialize
        """
        _validate_checkout_payload(payload, "a transaction")
        return self._client.request(
            "POST",
            self._INITIALIZE_TRANSACTION_ENDPOINT,
            body=payload,
            options=options,
        )

    def initialize_dva(
        self,
        payload: InitializeDvaPayload,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Initialize a transaction with a Dynamic Virtual Account (DVA).

        POST /api/transaction-service/external/v1/transaction-initialize/dva
        """
        _validate_checkout_payload(payload, "a DVA transaction")
        return self._client.request(
            "POST",
            self._INITIALIZE_DVA_ENDPOINT,
            body=payload,
            options=options,
        )
