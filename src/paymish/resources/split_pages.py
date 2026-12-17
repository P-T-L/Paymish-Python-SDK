from collections.abc import Mapping
from typing import Any, NotRequired, TypedDict, TypeGuard
from urllib.parse import quote, urlencode

from ..client import HttpClient

SplitPageId = int | str


class SplitPageIdObject(TypedDict, total=False):
    id: SplitPageId


class SplitSubaccountConfig(TypedDict, total=False):
    share: int | float
    sub_account_id: str


class CreateSplitPagePayload(TypedDict):
    name: str
    type: str
    currency: str
    integration: int
    domain: str
    active: bool
    bearer_type: NotRequired[str]
    bearer_subaccount: NotRequired[str]
    createdAt: NotRequired[str]
    updatedAt: NotRequired[str]
    is_dynamic: NotRequired[bool]
    subaccounts: NotRequired[list[SplitSubaccountConfig]]
    id: NotRequired[int]
    split_code: NotRequired[str]


class GetAllSplitPagesParams(TypedDict):
    page: int
    limit: int
    sort: str
    searchString: NotRequired[str]
    status: NotRequired[bool]
    splitType: NotRequired[str]
    category: NotRequired[bool]


class UpdateSplitPagePayload(TypedDict, total=False):
    id: SplitPageId
    name: str
    type: str
    currency: str
    integration: int
    domain: str
    active: bool
    bearer_type: str
    bearer_subaccount: str
    is_dynamic: bool
    subaccounts: list[SplitSubaccountConfig]
    split_code: str


class SplitSubaccountActionPayload(TypedDict, total=False):
    id: SplitPageId
    share: int | float
    sub_account_id: str


class SplitPageRecord(TypedDict, total=False):
    id: SplitPageId
    name: str
    type: str
    currency: str
    integration: int
    domain: str
    active: bool
    bearer_type: str
    bearer_subaccount: str
    createdAt: str
    updatedAt: str
    is_dynamic: bool
    subaccounts: list[SplitSubaccountConfig]
    split_code: str


def _is_valid_id(value: Any) -> TypeGuard[SplitPageId]:
    """Return True if value is a non-None, non-bool, non-blank split page ID."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, int)


def _is_valid_number(value: Any) -> bool:
    """Return True if value is an int or float (excluding bool)."""
    return not isinstance(value, bool) and isinstance(value, (int, float))


def _resolve_split_page_id(
    identifier: SplitPageId | SplitPageIdObject | Mapping[str, Any],
    error_message: str,
) -> SplitPageId:
    """Extract and validate a split page ID from a primitive or mapping."""
    if isinstance(identifier, Mapping):
        raw_id = identifier.get("id")
    else:
        raw_id = identifier

    if not _is_valid_id(raw_id):
        raise ValueError(error_message)

    return raw_id


def _resolve_id_and_payload(
    identifier: SplitPageId | Mapping[str, Any],
    payload: Mapping[str, Any] | None,
    id_error_message: str,
) -> tuple[SplitPageId, Mapping[str, Any] | None]:
    """Resolve split page ID and payload when identifier may be an ID or object containing ID."""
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


class SplitPages:
    """Split page and split subaccount management endpoints for the Paymish API."""

    _SPLIT_PAGE_ENDPOINT = "/api/transaction-service/external/v1/split-page"
    _ALL_SPLIT_PAGES_ENDPOINT = "/api/transaction-service/external/v1/split-page/all"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def _split_page_path(self, split_page_id: SplitPageId, suffix: str = "") -> str:
        encoded_id = quote(str(split_page_id), safe="")
        return f"{self._SPLIT_PAGE_ENDPOINT}/{encoded_id}{suffix}"

    def create_split_page(
        self,
        payload: CreateSplitPagePayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a new split page.

        POST /api/transaction-service/external/v1/split-page
        """
        if (
            not isinstance(payload, Mapping)
            or not payload.get("name")
            or not payload.get("type")
            or not payload.get("currency")
            or not _is_valid_number(payload.get("integration"))
            or not payload.get("domain")
            or not isinstance(payload.get("active"), bool)
        ):
            raise ValueError(
                "Invalid payload: 'name', 'type', 'currency', 'integration', 'domain', and 'active'"
                " are required."
            )

        request_payload: dict[str, Any] = {
            "name": payload["name"],
            "type": payload["type"],
            "currency": payload["currency"],
            "integration": payload["integration"],
            "domain": payload["domain"],
            "active": payload["active"],
        }

        optional_keys = (
            "bearer_type",
            "bearer_subaccount",
            "createdAt",
            "updatedAt",
            "is_dynamic",
            "subaccounts",
            "id",
            "split_code",
        )
        for key in optional_keys:
            val = payload.get(key)
            if val is not None:
                request_payload[key] = val

        return self._client.request(
            "POST",
            self._SPLIT_PAGE_ENDPOINT,
            body=request_payload,
            options=options,
        )

    def get_all_split_pages(
        self,
        params: GetAllSplitPagesParams | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of all split pages with optional filters.

        GET /api/transaction-service/external/v1/split-page/all
        """
        if (
            not isinstance(params, Mapping)
            or not _is_valid_number(params.get("page"))
            or not _is_valid_number(params.get("limit"))
            or not isinstance(params.get("sort"), str)
            or not params["sort"].strip()
        ):
            raise ValueError(
                "Invalid parameters: 'page', 'limit', and 'sort' are required to retrieve split "
                "pages."
            )

        query_pairs: list[tuple[str, str]] = [
            ("page", str(params["page"])),
            ("limit", str(params["limit"])),
            ("sort", str(params["sort"])),
        ]

        search_string = params.get("searchString")
        if search_string is not None and str(search_string) != "":
            query_pairs.append(("searchString", str(search_string)))

        status = params.get("status")
        if status is not None:
            query_pairs.append(("status", "true" if bool(status) else "false"))

        split_type = params.get("splitType")
        if split_type is not None and str(split_type) != "":
            query_pairs.append(("splitType", str(split_type)))

        category = params.get("category")
        if category is not None:
            query_pairs.append(("category", "true" if bool(category) else "false"))

        endpoint = f"{self._ALL_SPLIT_PAGES_ENDPOINT}?{urlencode(query_pairs)}"
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_split_page_by_id(
        self,
        identifier: SplitPageId | SplitPageIdObject | Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a split page by its unique identifier.

        GET /api/transaction-service/external/v1/split-page/{id}
        """
        split_page_id = _resolve_split_page_id(
            identifier,
            "Invalid parameter: 'id' is required to retrieve a split page.",
        )
        return self._client.request(
            "GET",
            self._split_page_path(split_page_id),
            body=None,
            options=options,
        )

    def update_split_page(
        self,
        identifier: SplitPageId | UpdateSplitPagePayload | Mapping[str, Any],
        payload: UpdateSplitPagePayload | Mapping[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update an existing split page by ID.

        PUT /api/transaction-service/external/v1/split-page/{id}
        """
        split_page_id, resolved_payload = _resolve_id_and_payload(
            identifier,
            payload,
            "Invalid parameter: 'id' is required to update a split page.",
        )

        if not isinstance(resolved_payload, Mapping):
            raise ValueError("Invalid payload: Update payload is required.")

        return self._client.request(
            "PUT",
            self._split_page_path(split_page_id),
            body=dict(resolved_payload),
            options=options,
        )

    def delete_split_page(
        self,
        identifier: SplitPageId | SplitPageIdObject | Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Delete a split page by its ID.

        DELETE /api/transaction-service/external/v1/split-page/{id}
        """
        split_page_id = _resolve_split_page_id(
            identifier,
            "Invalid parameter: 'id' is required to delete a split page.",
        )
        return self._client.request(
            "DELETE",
            self._split_page_path(split_page_id),
            body=None,
            options=options,
        )

    def add_subaccount_to_split_page(
        self,
        identifier: SplitPageId | SplitSubaccountActionPayload | Mapping[str, Any],
        payload: SplitSubaccountActionPayload | Mapping[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Add a subaccount to an existing split page.

        POST /api/transaction-service/external/v1/split-page/{id}/subaccount/add
        """
        split_page_id, resolved_payload = _resolve_id_and_payload(
            identifier,
            payload,
            "Invalid parameter: 'id' is required to add a subaccount to a split page.",
        )

        if (
            not isinstance(resolved_payload, Mapping)
            or not _is_valid_number(resolved_payload.get("share"))
            or not resolved_payload.get("sub_account_id")
        ):
            raise ValueError("Invalid payload: 'share' and 'sub_account_id' are required.")

        return self._client.request(
            "POST",
            self._split_page_path(split_page_id, "/subaccount/add"),
            body={
                "share": resolved_payload["share"],
                "sub_account_id": resolved_payload["sub_account_id"],
            },
            options=options,
        )

    def update_subaccount_in_split_page(
        self,
        identifier: SplitPageId | SplitSubaccountActionPayload | Mapping[str, Any],
        payload: SplitSubaccountActionPayload | Mapping[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update a subaccount in an existing split page.

        PUT /api/transaction-service/external/v1/split-page/{id}/subaccount/update
        """
        split_page_id, resolved_payload = _resolve_id_and_payload(
            identifier,
            payload,
            "Invalid parameter: 'id' is required to update a subaccount in a split page.",
        )

        if (
            not isinstance(resolved_payload, Mapping)
            or not _is_valid_number(resolved_payload.get("share"))
            or not resolved_payload.get("sub_account_id")
        ):
            raise ValueError("Invalid payload: 'share' and 'sub_account_id' are required.")

        return self._client.request(
            "PUT",
            self._split_page_path(split_page_id, "/subaccount/update"),
            body=dict(resolved_payload),
            options=options,
        )

    def delete_subaccount_from_split_page(
        self,
        identifier: SplitPageId | SplitPageIdObject | Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Delete or remove a subaccount from a split page.

        DELETE /api/transaction-service/external/v1/split-page/{id}/subaccount/delete
        """
        split_page_id = _resolve_split_page_id(
            identifier,
            "Invalid parameter: 'id' is required to delete a subaccount from a split page.",
        )
        return self._client.request(
            "DELETE",
            self._split_page_path(split_page_id, "/subaccount/delete"),
            body=None,
            options=options,
        )
