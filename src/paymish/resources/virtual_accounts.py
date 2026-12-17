from collections.abc import Mapping
from typing import Any, TypedDict, TypeGuard
from urllib.parse import quote, urlencode

from ..client import HttpClient

VirtualAccountId = str | int


class ListVirtualAccountsParams(TypedDict, total=False):
    page: int
    limit: int


class CreateVirtualAccountPayload(TypedDict, total=False):
    customerId: VirtualAccountId
    accountName: str
    currency: str
    bankCode: str
    isLive: bool


class UpdateVirtualAccountPayload(TypedDict, total=False):
    accountName: str
    active: bool
    isLive: bool


class VirtualAccountRecord(TypedDict, total=False):
    id: VirtualAccountId
    accountNumber: str
    accountName: str
    bankName: str
    bankCode: str
    currency: str
    active: bool
    isLive: bool


def _is_valid_account_id(value: Any) -> TypeGuard[VirtualAccountId]:
    """Return True if value is a non-None, non-bool, non-blank virtual account ID."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, int)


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


class VirtualAccounts:
    """Virtual account management endpoints for the Paymish API."""

    _VIRTUAL_ACCOUNTS_ENDPOINT = "/api/transaction-service/external/v1/virtual-accounts"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def _account_path(self, account_id: VirtualAccountId) -> str:
        encoded_id = quote(str(account_id).strip(), safe="")
        return f"{self._VIRTUAL_ACCOUNTS_ENDPOINT}/{encoded_id}"

    def list_virtual_accounts(
        self,
        params: ListVirtualAccountsParams | Mapping[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a list of virtual accounts.

        GET /api/transaction-service/external/v1/virtual-accounts
        """
        query_string = _encode_query(params)
        endpoint = (
            f"{self._VIRTUAL_ACCOUNTS_ENDPOINT}?{query_string}"
            if query_string
            else self._VIRTUAL_ACCOUNTS_ENDPOINT
        )
        return self._client.request("GET", endpoint, body=None, options=options)

    def create_virtual_account(
        self,
        payload: CreateVirtualAccountPayload | Mapping[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a virtual account.

        POST /api/transaction-service/external/v1/virtual-accounts
        """
        if payload is not None and not isinstance(payload, Mapping):
            raise ValueError(
                "Invalid payload: payload object is required to create a virtual account."
            )

        body = dict(payload) if isinstance(payload, Mapping) else {}
        return self._client.request(
            "POST",
            self._VIRTUAL_ACCOUNTS_ENDPOINT,
            body=body,
            options=options,
        )

    def get_virtual_account(
        self,
        account_id: VirtualAccountId,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve virtual account details by ID.

        GET /api/transaction-service/external/v1/virtual-accounts/{id}
        """
        if not _is_valid_account_id(account_id):
            raise ValueError("Invalid parameter: 'id' is required to retrieve a virtual account.")

        return self._client.request(
            "GET",
            self._account_path(account_id),
            body=None,
            options=options,
        )

    def update_virtual_account(
        self,
        account_id: VirtualAccountId,
        payload: UpdateVirtualAccountPayload | Mapping[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update a virtual account by ID.

        PUT /api/transaction-service/external/v1/virtual-accounts/{id}
        """
        if not _is_valid_account_id(account_id):
            raise ValueError("Invalid parameter: 'id' is required to update a virtual account.")

        if payload is not None and not isinstance(payload, Mapping):
            raise ValueError(
                "Invalid payload: payload object is required to update a virtual account."
            )

        body = dict(payload) if isinstance(payload, Mapping) else {}
        return self._client.request(
            "PUT",
            self._account_path(account_id),
            body=body,
            options=options,
        )
