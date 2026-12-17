from collections.abc import Mapping
from typing import Any, NotRequired, TypedDict, TypeGuard
from urllib.parse import quote, urlencode

from paymish.client import HttpClient

SubaccountId = int | str


class SubaccountIdObject(TypedDict, total=False):
    id: SubaccountId


class CreateSubaccountPayload(TypedDict):
    business_name: str
    account_number: str
    percentage_charge: int | float
    currency: str
    bank: int
    account_name: str


class GetAllSubaccountsParams(TypedDict):
    page: int
    limit: int
    sort: str
    sortKey: str
    searchString: NotRequired[str]


class UpdateSubaccountPayload(TypedDict, total=False):
    id: SubaccountId
    business_name: str
    account_number: str
    percentage_charge: int | float
    currency: str
    bank: int
    account_name: str
    active: bool
    migrate: bool


class SubaccountRecord(TypedDict, total=False):
    id: SubaccountId
    subaccount_code: str
    business_name: str
    account_number: str
    percentage_charge: int | float
    currency: str
    bank: int
    account_name: str
    active: bool
    migrate: bool


def _is_valid_id(value: Any) -> TypeGuard[SubaccountId]:
    """Return True if value is a non-None, non-bool, non-blank subaccount ID."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, int)


def _is_valid_number(value: Any) -> bool:
    """Return True if value is an int or float (excluding bool)."""
    return not isinstance(value, bool) and isinstance(value, (int, float))


def _resolve_subaccount_id(
    identifier: SubaccountId | SubaccountIdObject | Mapping[str, Any],
    error_message: str,
) -> SubaccountId:
    """Extract and validate a subaccount ID from a primitive or mapping."""
    if isinstance(identifier, Mapping):
        raw_id = identifier.get("id")
    else:
        raw_id = identifier

    if not _is_valid_id(raw_id):
        raise ValueError(error_message)

    return raw_id


def _resolve_id_and_payload(
    identifier: SubaccountId | Mapping[str, Any],
    payload: Mapping[str, Any] | None,
    id_error_message: str,
) -> tuple[SubaccountId, Mapping[str, Any] | None]:
    """Resolve subaccount ID and payload when identifier may be an ID or object containing ID."""
    resolved_payload: Mapping[str, Any] | None = payload
    raw_id: Any = identifier

    if isinstance(identifier, Mapping):
        if "id" in identifier and identifier.get("id") is not None:
            raw_id = identifier.get("id")
        if resolved_payload is None:
            resolved_payload = identifier

    if not _is_valid_id(raw_id):
        raise ValueError(id_error_message)

    return raw_id, resolved_payload


class Subaccounts:
    """Subaccount management endpoints for the Paymish API."""

    _SUBACCOUNTS_ENDPOINT = "/api/transaction-service/external/v1/subaccounts/"
    _ALL_SUBACCOUNTS_ENDPOINT = "/api/transaction-service/external/v1/subaccounts/all"
    _SUBACCOUNT_BY_ID_PREFIX = "/api/transaction-service/external/v1/subaccounts"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def _subaccount_path(self, subaccount_id: SubaccountId) -> str:
        encoded_id = quote(str(subaccount_id), safe="")
        return f"{self._SUBACCOUNT_BY_ID_PREFIX}/{encoded_id}"

    def create_subaccount(
        self,
        payload: CreateSubaccountPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a new subaccount.

        POST /api/transaction-service/external/v1/subaccounts/
        """
        if (
            not isinstance(payload, Mapping)
            or not payload.get("business_name")
            or not payload.get("account_number")
            or not _is_valid_number(payload.get("percentage_charge"))
            or not payload.get("currency")
            or not _is_valid_number(payload.get("bank"))
            or not payload.get("account_name")
        ):
            raise ValueError(
                "Invalid payload: 'business_name', 'account_number', 'percentage_charge', "
                "'currency', 'bank', and 'account_name' are required."
            )

        return self._client.request(
            "POST",
            self._SUBACCOUNTS_ENDPOINT,
            body=dict(payload),
            options=options,
        )

    def get_all_subaccounts(
        self,
        params: GetAllSubaccountsParams | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of all subaccounts with required and optional filters.

        GET /api/transaction-service/external/v1/subaccounts/all
        """
        if (
            not isinstance(params, Mapping)
            or not _is_valid_number(params.get("page"))
            or not _is_valid_number(params.get("limit"))
            or not isinstance(params.get("sort"), str)
            or not params["sort"].strip()
            or not isinstance(params.get("sortKey"), str)
            or not params["sortKey"].strip()
        ):
            raise ValueError(
                "Invalid parameters: 'page', 'limit', 'sort', and 'sortKey' are required to "
                "retrieve subaccounts."
            )

        query_pairs: list[tuple[str, str]] = [
            ("page", str(params["page"])),
            ("limit", str(params["limit"])),
            ("sort", str(params["sort"])),
            ("sortKey", str(params["sortKey"])),
        ]

        search_string = params.get("searchString")
        if search_string is not None and str(search_string) != "":
            query_pairs.append(("searchString", str(search_string)))

        endpoint = f"{self._ALL_SUBACCOUNTS_ENDPOINT}?{urlencode(query_pairs)}"
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_subaccount_by_id(
        self,
        identifier: SubaccountId | SubaccountIdObject | Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a subaccount by its unique identifier.

        GET /api/transaction-service/external/v1/subaccounts/{id}
        """
        subaccount_id = _resolve_subaccount_id(
            identifier,
            "Invalid parameter: 'id' is required to retrieve a subaccount.",
        )
        return self._client.request(
            "GET",
            self._subaccount_path(subaccount_id),
            body=None,
            options=options,
        )

    def update_subaccount(
        self,
        identifier: SubaccountId | UpdateSubaccountPayload | Mapping[str, Any],
        payload: UpdateSubaccountPayload | Mapping[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update an existing subaccount by ID.

        PUT /api/transaction-service/external/v1/subaccounts/{id}
        """
        subaccount_id, resolved_payload = _resolve_id_and_payload(
            identifier,
            payload,
            "Invalid parameter: 'id' is required to update a subaccount.",
        )

        if not isinstance(resolved_payload, Mapping):
            raise ValueError("Invalid payload: Update payload is required.")

        return self._client.request(
            "PUT",
            self._subaccount_path(subaccount_id),
            body=dict(resolved_payload),
            options=options,
        )

    def delete_subaccount(
        self,
        identifier: SubaccountId | SubaccountIdObject | Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Delete a subaccount by its unique identifier.

        DELETE /api/transaction-service/external/v1/subaccounts/{id}
        """
        subaccount_id = _resolve_subaccount_id(
            identifier,
            "Invalid parameter: 'id' is required to delete a subaccount.",
        )
        return self._client.request(
            "DELETE",
            self._subaccount_path(subaccount_id),
            body=None,
            options=options,
        )
