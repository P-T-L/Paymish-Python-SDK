from collections.abc import Mapping
from typing import Any, TypedDict
from urllib.parse import quote, urlencode

from ..client import HttpClient


class ListDedicatedAccountsParams(TypedDict, total=False):
    page: int
    limit: int
    search: str


class DedicatedAccountIdentifierObject(TypedDict, total=False):
    customerId: int | str
    id: int | str


class RequeryDedicatedAccountParams(TypedDict):
    account_number: str
    provider_slug: str
    date: str


class AssignDedicatedAccountPayload(TypedDict):
    first_name: str
    last_name: str
    email: str
    phone: str


class DedicatedVirtualAccountRecord(TypedDict, total=False):
    id: int | str
    customerId: int | str
    account_number: str
    account_name: str
    bank_name: str
    provider_slug: str
    active: bool


def _resolve_customer_id(
    identifier: int | str | DedicatedAccountIdentifierObject,
    action_label: str,
) -> str:
    """Extract and validate a customer identifier for path interpolation."""
    if isinstance(identifier, dict):
        raw_id = (
            identifier.get("customerId")
            if identifier.get("customerId") is not None
            else identifier.get("id")
        )
    else:
        raw_id = identifier

    if raw_id is None or isinstance(raw_id, bool):
        raise ValueError(
            f"Invalid parameter: 'customerId' is required to {action_label} a dedicated "
            "virtual account."
        )

    str_id = str(raw_id).strip() if isinstance(raw_id, str) else str(raw_id)
    if not str_id:
        raise ValueError(
            f"Invalid parameter: 'customerId' is required to {action_label} a "
            "dedicated virtual account."
        )

    return str_id


def _encode_query_params(params: Mapping[str, Any]) -> str:
    """Serialize non-None query parameters into a URL-encoded query string."""
    query_pairs: list[tuple[str, str]] = []
    for key, value in params.items():
        if value is not None:
            if isinstance(value, bool):
                query_pairs.append((key, "true" if value else "false"))
            else:
                query_pairs.append((key, str(value)))
    return urlencode(query_pairs)


class DedicatedVirtualAccount:
    """Dedicated virtual account endpoints for the Paymish API."""

    _ACCOUNTS_ENDPOINT = "/api/transaction-service/external/v1/dedicated-virtual-accounts"
    _REQUERY_ENDPOINT = "/api/transaction-service/external/v1/dedicated-virtual-accounts/requery"
    _ASSIGN_ENDPOINT = "/api/transaction-service/external/v1/dedicated-virtual-accounts/assign"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def create_account(
        self,
        payload: dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a new dedicated virtual account.

        POST /api/transaction-service/external/v1/dedicated-virtual-accounts
        """
        if not isinstance(payload, dict) or not payload:
            raise ValueError(
                "Invalid payload: A valid payload object is required to create a "
                "dedicated virtual account."
            )

        return self._client.request(
            "POST",
            self._ACCOUNTS_ENDPOINT,
            body=payload,
            options=options,
        )

    def list_accounts(
        self,
        params: ListDedicatedAccountsParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of dedicated virtual accounts.

        GET /api/transaction-service/external/v1/dedicated-virtual-accounts
        """
        merged: dict[str, Any] = {"page": 1, "limit": 10}
        if isinstance(params, dict):
            merged.update(params)

        query_string = _encode_query_params(merged)
        endpoint = (
            f"{self._ACCOUNTS_ENDPOINT}?{query_string}" if query_string else self._ACCOUNTS_ENDPOINT
        )
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_account_by_customer_id(
        self,
        identifier: int | str | DedicatedAccountIdentifierObject,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a dedicated virtual account by customer ID.

        GET /api/transaction-service/external/v1/dedicated-virtual-accounts/{customerId}
        """
        customer_id = _resolve_customer_id(identifier, "retrieve")
        encoded_id = quote(customer_id, safe="")
        endpoint = f"{self._ACCOUNTS_ENDPOINT}/{encoded_id}"
        return self._client.request("GET", endpoint, body=None, options=options)

    def update_account_by_customer_id(
        self,
        identifier: int | str | DedicatedAccountIdentifierObject,
        payload: dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update a dedicated virtual account by customer ID.

        PUT /api/transaction-service/external/v1/dedicated-virtual-accounts/{customerId}
        """
        customer_id = _resolve_customer_id(identifier, "update")

        if not isinstance(payload, dict) or not payload:
            raise ValueError(
                "Invalid payload: A valid payload object is required to update a "
                "dedicated virtual account."
            )

        encoded_id = quote(customer_id, safe="")
        endpoint = f"{self._ACCOUNTS_ENDPOINT}/{encoded_id}"
        return self._client.request("PUT", endpoint, body=payload, options=options)

    def requery_account(
        self,
        params: RequeryDedicatedAccountParams | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Requery the status of a dedicated virtual account.

        GET /api/transaction-service/external/v1/dedicated-virtual-accounts/requery
        """
        if (
            not isinstance(params, dict)
            or not params.get("account_number")
            or not params.get("provider_slug")
        ):
            raise ValueError(
                "Invalid parameters: 'account_number' and 'provider_slug' are "
                "required query parameters."
            )

        query_string = _encode_query_params(params)
        endpoint = (
            f"{self._REQUERY_ENDPOINT}?{query_string}" if query_string else self._REQUERY_ENDPOINT
        )
        return self._client.request("GET", endpoint, body=None, options=options)

    def assign_account(
        self,
        payload: AssignDedicatedAccountPayload,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Assign a dedicated virtual account.

        POST /api/transaction-service/external/v1/dedicated-virtual-accounts/assign
        """
        if (
            not isinstance(payload, dict)
            or not payload.get("first_name")
            or not payload.get("last_name")
            or not payload.get("email")
            or not payload.get("phone")
        ):
            raise ValueError(
                "Invalid payload: 'email', 'first_name', 'last_name', and 'phone' "
                "are required fields."
            )

        return self._client.request(
            "POST",
            self._ASSIGN_ENDPOINT,
            body=payload,
            options=options,
        )
