from typing import Any, TypedDict
from urllib.parse import urlencode

from ..client import HttpClient


class BankItem(TypedDict, total=False):
    name: str
    code: str
    slug: str
    active: bool
    country: str
    currency: str


class ResolveAccountParams(TypedDict):
    account_number: str
    bank_code: str


class ResolvedAccountData(TypedDict, total=False):
    account_number: str
    account_name: str
    bank_code: str
    bank_id: int | str


class Banks:
    """Bank listing and account resolution endpoints for the Paymish API."""

    _BANK_ENDPOINT = "/api/transaction-service/external/v1/bank"
    _RESOLVE_ACCOUNT_ENDPOINT = "/api/transaction-service/external/v1/bank/resolve"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def list(self, options: dict[str, Any] | None = None) -> dict[str, Any]:
        """Retrieve the list of banks supported by Paymish.

        GET /api/transaction-service/external/v1/bank
        """
        return self._client.request("GET", self._BANK_ENDPOINT, body=None, options=options)

    def resolve_account(
        self, params: ResolveAccountParams, options: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Confirm that an account number exists at a bank and return the account details.

        GET /api/transaction-service/external/v1/bank/resolve
        """
        if not params or not params.get("account_number") or not params.get("bank_code"):
            raise ValueError(
                "Invalid parameters: Both 'account_number' and 'bank_code' are required "
                "to resolve an account."
            )

        query_string = urlencode(
            {"account_number": params["account_number"], "bank_code": params["bank_code"]}
        )
        endpoint = f"{self._RESOLVE_ACCOUNT_ENDPOINT}?{query_string}"
        return self._client.request("GET", endpoint, body=None, options=options)
