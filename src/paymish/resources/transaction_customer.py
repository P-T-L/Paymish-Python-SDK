from collections.abc import Mapping
from typing import Any, TypedDict, TypeGuard
from urllib.parse import quote, urlencode

from ..client import HttpClient

TransactionCustomerId = str | int


class ListTransactionCustomersParams(TypedDict, total=False):
    page: int
    limit: int
    search: str


class TransactionCustomerIdentifierObject(TypedDict, total=False):
    id: TransactionCustomerId
    customerId: TransactionCustomerId


class TransactionCustomerRecord(TypedDict, total=False):
    id: TransactionCustomerId
    customerId: TransactionCustomerId
    email: str
    firstName: str
    lastName: str
    phoneNumber: str


def _is_valid_customer_id(value: Any) -> TypeGuard[TransactionCustomerId]:
    """Return True if value is a non-None, non-bool, non-blank customer identifier."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, int)


def _encode_query(params: Mapping[str, Any] | None) -> str:
    """Serialize non-None query parameters and format booleans as lowercase strings."""
    if not isinstance(params, Mapping) or not params:
        return ""

    query_pairs: list[tuple[str, str]] = []
    for key, value in params.items():
        if value is None:
            continue
        if isinstance(value, bool):
            query_pairs.append((key, "true" if value else "false"))
        else:
            query_pairs.append((key, str(value)))

    return urlencode(query_pairs)


def _resolve_customer_id(
    identifier: TransactionCustomerId | TransactionCustomerIdentifierObject | Mapping[str, Any],
    error_message: str,
) -> TransactionCustomerId:
    """Extract and validate a customer ID from a primitive or identifier mapping."""
    if isinstance(identifier, Mapping):
        raw_id = (
            identifier.get("id")
            if identifier.get("id") is not None
            else identifier.get("customerId")
        )
    else:
        raw_id = identifier

    if not _is_valid_customer_id(raw_id):
        raise ValueError(error_message)

    return raw_id


class TransactionCustomer:
    """Transaction service customer endpoints for the Paymish API."""

    _CUSTOMERS_ENDPOINT = "/api/transaction-service/external/v1/customers"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def _customer_path(self, customer_id: TransactionCustomerId) -> str:
        encoded_id = quote(str(customer_id), safe="")
        return f"{self._CUSTOMERS_ENDPOINT}/{encoded_id}"

    def list_customers(
        self,
        params: ListTransactionCustomersParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of transaction customers.

        GET /api/transaction-service/external/v1/customers
        """
        query_string = _encode_query(params)
        endpoint = (
            f"{self._CUSTOMERS_ENDPOINT}?{query_string}"
            if query_string
            else self._CUSTOMERS_ENDPOINT
        )
        return self._client.request("GET", endpoint, body=None, options=options)

    def create_customer(
        self,
        payload: Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a new customer in the transaction service.

        POST /api/transaction-service/external/v1/customers
        """
        if not isinstance(payload, Mapping):
            raise ValueError(
                "Invalid payload: A valid payload object is required to create a transaction "
                "customer."
            )

        return self._client.request(
            "POST",
            self._CUSTOMERS_ENDPOINT,
            body=dict(payload),
            options=options,
        )

    def get_customer_by_id(
        self,
        identifier: TransactionCustomerId | TransactionCustomerIdentifierObject | Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve transaction customer details by ID.

        GET /api/transaction-service/external/v1/customers/{id}
        """
        customer_id = _resolve_customer_id(
            identifier,
            "Invalid parameter: 'customerId' (or 'id') is required.",
        )
        return self._client.request(
            "GET",
            self._customer_path(customer_id),
            body=None,
            options=options,
        )

    def update_customer(
        self,
        identifier: TransactionCustomerId | TransactionCustomerIdentifierObject | Mapping[str, Any],
        payload: Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update an existing transaction customer by ID.

        PUT /api/transaction-service/external/v1/customers/{id}
        """
        customer_id = _resolve_customer_id(
            identifier,
            "Invalid parameter: 'customerId' (or 'id') is required to update a customer.",
        )

        if not isinstance(payload, Mapping):
            raise ValueError(
                "Invalid payload: A valid payload object is required to update a transaction "
                "customer."
            )

        return self._client.request(
            "PUT",
            self._customer_path(customer_id),
            body=dict(payload),
            options=options,
        )
