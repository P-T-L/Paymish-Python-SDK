from collections.abc import Mapping
from typing import Any, TypedDict, TypeGuard
from urllib.parse import quote, urlencode

from ..client import HttpClient

UtilityEntityId = int | str


class BillerGroupRecord(TypedDict, total=False):
    id: UtilityEntityId
    name: str
    slug: str


class BillerRecord(TypedDict, total=False):
    id: UtilityEntityId
    groupId: UtilityEntityId
    name: str
    slug: str


class UtilityPackageRecord(TypedDict, total=False):
    id: UtilityEntityId
    billerId: UtilityEntityId
    name: str
    slug: str
    amount: int | float


class UtilityCustomerLookupPayload(TypedDict, total=False):
    customerId: str
    billerId: UtilityEntityId
    productName: str


class UtilityCustomerLookupResult(TypedDict, total=False):
    customerName: str
    customerId: str


class ProcessUtilityPaymentPayload(TypedDict, total=False):
    paymentReference: str
    customerId: str
    packageSlug: str
    channel: str
    amount: int | float
    customerName: str
    phoneNumber: str
    email: str
    accountNumber: str


class UtilityPaymentRecord(TypedDict, total=False):
    id: UtilityEntityId
    paymentReference: str
    status: str
    amount: int | float


class UtilityPaymentLookupParams(TypedDict):
    paymentReference: str


def _is_valid_entity_id(value: Any) -> TypeGuard[UtilityEntityId]:
    """Return True if value is a non-None, non-bool, non-blank utility ID."""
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


class Utility:
    """Utility biller groups, packages, customer lookup, and payment endpoints."""

    _BASE_UTILITY_ENDPOINT = "/api/payment-service/external/v1/utility"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def _utility_url(self, path: str, params: Mapping[str, Any] | None = None) -> str:
        base = f"{self._BASE_UTILITY_ENDPOINT}/{path.lstrip('/')}"
        query_string = _encode_query(params)
        return f"{base}?{query_string}" if query_string else base

    def _fetch_by_id(
        self,
        path_template: str,
        entity_id: UtilityEntityId,
        error_message: str,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Shared helper for GET utility endpoints keyed by a path ID."""
        if not _is_valid_entity_id(entity_id):
            raise ValueError(error_message)

        encoded_id = quote(str(entity_id).strip(), safe="")
        endpoint = f"{self._BASE_UTILITY_ENDPOINT}/{path_template.format(id=encoded_id)}"
        return self._client.request("GET", endpoint, body=None, options=options)

    def fetch_biller_groups(
        self,
        params: Mapping[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Fetch biller groups.

        GET /api/payment-service/external/v1/utility/biller-groups
        """
        endpoint = self._utility_url("biller-groups", params)
        return self._client.request("GET", endpoint, body=None, options=options)

    def fetch_billers_by_group_id(
        self,
        group_id: UtilityEntityId,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Fetch billers by biller group ID.

        GET /api/payment-service/external/v1/utility/billers/group/{groupId}
        """
        return self._fetch_by_id(
            "billers/group/{id}",
            group_id,
            "Invalid parameter: 'groupId' is required to fetch billers by group ID.",
            options=options,
        )

    def fetch_packages_by_biller_id(
        self,
        biller_id: UtilityEntityId,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Fetch packages by biller ID.

        GET /api/payment-service/external/v1/utility/packages/biller/{billerId}
        """
        return self._fetch_by_id(
            "packages/biller/{id}",
            biller_id,
            "Invalid parameter: 'billerId' is required to fetch packages by biller ID.",
            options=options,
        )

    def customer_lookup(
        self,
        payload: UtilityCustomerLookupPayload | Mapping[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Perform a customer lookup for utilities.

        POST /api/payment-service/external/v1/utility/transactions/customer-lookup
        """
        if payload is not None and not isinstance(payload, Mapping):
            raise ValueError("Invalid payload: payload object is required for customer lookup.")

        body = dict(payload) if isinstance(payload, Mapping) else {}
        return self._client.request(
            "POST",
            self._utility_url("transactions/customer-lookup"),
            body=body,
            options=options,
        )

    def process_payment(
        self,
        payload: ProcessUtilityPaymentPayload | Mapping[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Process a utility payment.

        POST /api/payment-service/external/v1/utility/transactions/process-payment
        """
        if payload is not None and not isinstance(payload, Mapping):
            raise ValueError("Invalid payload: payload object is required to process payment.")

        body = dict(payload) if isinstance(payload, Mapping) else {}
        return self._client.request(
            "POST",
            self._utility_url("transactions/process-payment"),
            body=body,
            options=options,
        )

    def payment_lookup(
        self,
        params: UtilityPaymentLookupParams | Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Perform a payment lookup for utilities.

        GET /api/payment-service/external/v1/utility/transactions/payment-lookup
        """
        if not isinstance(params, Mapping):
            raise ValueError(
                "Invalid parameters: 'paymentReference' is required to perform payment lookup."
            )

        payment_ref = params.get("paymentReference")
        if not isinstance(payment_ref, str) or not payment_ref.strip():
            raise ValueError(
                "Invalid parameters: 'paymentReference' is required to perform payment lookup."
            )

        endpoint = self._utility_url("transactions/payment-lookup", params)
        return self._client.request("GET", endpoint, body=None, options=options)
