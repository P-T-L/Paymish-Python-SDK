from typing import Any, NotRequired, TypedDict
from urllib.parse import urlencode

from ..client import HttpClient


class CreateCustomerPayload(TypedDict):
    email: str
    firstName: str
    lastName: str
    phoneNumber: str
    countryId: int
    dialingCodeId: NotRequired[int]
    businessId: NotRequired[int]


class UpdateCustomerPayload(TypedDict):
    customerReference: str
    firstName: NotRequired[str]
    lastName: NotRequired[str]
    phoneNumber: NotRequired[str]
    dialingCodeId: NotRequired[int]


class ListCustomersParams(TypedDict, total=False):
    page: int
    limit: int
    search: str


class BlacklistCustomerPayload(TypedDict):
    customerReference: str
    isBlackListed: bool


class CustomerIdentifierObject(TypedDict, total=False):
    customerId: int | str
    id: int | str
    customerReference: int | str


class CustomerRecord(TypedDict, total=False):
    id: int | str
    customerReference: str
    email: str
    firstName: str
    lastName: str
    phoneNumber: str
    countryId: int | str
    dialingCodeId: int | str
    businessId: int | str
    isBlackListed: bool


def _parse_customer_id(identifier: int | str | CustomerIdentifierObject) -> int:
    """Extract and validate a positive/integer customer ID from primitives or dicts."""
    if isinstance(identifier, dict):
        raw_id = (
            identifier.get("customerId")
            if identifier.get("customerId") is not None
            else (
                identifier.get("id")
                if identifier.get("id") is not None
                else identifier.get("customerReference")
            )
        )
    else:
        raw_id = identifier

    if raw_id is None or isinstance(raw_id, bool):
        raise ValueError("Invalid parameter: 'customerId' must be a valid integer.")

    if isinstance(raw_id, int):
        return raw_id

    if isinstance(raw_id, str):
        stripped = raw_id.strip()
        if not stripped:
            raise ValueError("Invalid parameter: 'customerId' must be a valid integer.")
        try:
            return int(stripped)
        except ValueError as exc:
            raise ValueError("Invalid parameter: 'customerId' must be a valid integer.") from exc

    # for floats, lists and other untyped/unexpected inputs
    raise ValueError("Invalid parameter: 'customerId' must be a valid integer.")


class Customer:
    """Customer management endpoints for the Paymish API."""

    _CREATE_ENDPOINT = "/api/customer-service/external/v1/create"
    _UPDATE_ENDPOINT = "/api/customer-service/external/v1/customer-update"
    _LIST_ENDPOINT = "/api/customer-service/external/v1/list"
    _BLACKLIST_ENDPOINT = "/api/customer-service/external/v1/black-listed"
    _GET_BY_ID_ENDPOINT = "/api/customer-service/external/v1/get-customer-by-id"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def create_customer(
        self, payload: CreateCustomerPayload, options: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Create a new customer record.

        POST /api/customer-service/external/v1/create
        """
        if (
            not payload
            or not payload.get("email")
            or not payload.get("firstName")
            or not payload.get("lastName")
            or not payload.get("phoneNumber")
            or payload.get("countryId") is None
        ):
            raise ValueError(
                "Invalid payload: 'email', 'firstName', 'lastName', 'phoneNumber', "
                "and 'countryId' are required fields."
            )

        return self._client.request("POST", self._CREATE_ENDPOINT, body=payload, options=options)

    def update_customer(
        self, payload: UpdateCustomerPayload, options: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Update an existing customer record.

        PUT /api/customer-service/external/v1/customer-update
        """
        if not payload or not payload.get("customerReference"):
            raise ValueError(
                "Invalid payload: 'customerReference' is required to update a customer."
            )

        return self._client.request("PUT", self._UPDATE_ENDPOINT, body=payload, options=options)

    def list_customers(
        self,
        params: ListCustomersParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of customers.

        GET /api/customer-service/external/v1/list
        """
        merged: dict[str, Any] = {"page": 1, "limit": 10}
        if isinstance(params, dict):
            merged.update(params)

        query_pairs: list[tuple[str, str]] = []
        for key, value in merged.items():
            if value is not None:
                if isinstance(value, bool):
                    query_pairs.append((key, "true" if value else "false"))
                else:
                    query_pairs.append((key, str(value)))

        endpoint = self._LIST_ENDPOINT
        if query_pairs:
            endpoint = f"{endpoint}?{urlencode(query_pairs)}"

        return self._client.request("GET", endpoint, body=None, options=options)

    def blacklist_customer(
        self, payload: BlacklistCustomerPayload, options: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Blacklist or whitelist a customer.

        PUT /api/customer-service/external/v1/black-listed
        """
        if (
            not payload
            or not payload.get("customerReference")
            or not isinstance(payload.get("isBlackListed"), bool)
        ):
            raise ValueError(
                "Invalid payload: 'customerReference' (string) and 'isBlackListed' (boolean) "
                "are required fields."
            )

        return self._client.request("PUT", self._BLACKLIST_ENDPOINT, body=payload, options=options)

    def get_customer_by_id(
        self,
        identifier: int | str | CustomerIdentifierObject,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve customer details by ID.

        GET /api/customer-service/external/v1/get-customer-by-id
        """
        customer_id = _parse_customer_id(identifier)
        endpoint = f"{self._GET_BY_ID_ENDPOINT}?customerId={customer_id}"
        return self._client.request("GET", endpoint, body=None, options=options)
