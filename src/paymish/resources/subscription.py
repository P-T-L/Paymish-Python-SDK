from collections.abc import Mapping
from typing import Any, TypedDict, TypeGuard
from urllib.parse import quote, urlencode

from ..client import HttpClient

SubscriptionId = int | str


class SubscriptionIdObject(TypedDict, total=False):
    id: SubscriptionId


class GetAllSubscriptionsParams(TypedDict, total=False):
    page: int
    limit: int
    name: str
    status: str
    amount: int | float
    expiry_start: str
    expiry_end: str
    sort: str
    order: str


class CreateSubscriptionPayload(TypedDict):
    planId: SubscriptionId
    planName: str
    customerId: str
    amount: int | float
    nextPaymentDate: str
    startDate: str
    subscriptionCode: str
    paymentCount: int
    interval: str
    status: str


class UpdateSubscriptionPayload(TypedDict, total=False):
    id: SubscriptionId
    planId: SubscriptionId
    planName: str
    customerId: str
    amount: int | float
    nextPaymentDate: str
    startDate: str
    subscriptionCode: str
    paymentCount: int
    interval: str
    status: str


class SubscriptionRecord(TypedDict, total=False):
    id: SubscriptionId
    planId: SubscriptionId
    planName: str
    customerId: str
    amount: int | float
    nextPaymentDate: str
    startDate: str
    subscriptionCode: str
    paymentCount: int
    interval: str
    status: str


def _is_valid_id(value: Any) -> TypeGuard[SubscriptionId]:
    """Return True if value is a non-None, non-bool, non-blank subscription ID."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, int)


def _is_valid_number(value: Any) -> bool:
    """Return True if value is an int or float (excluding bool)."""
    return not isinstance(value, bool) and isinstance(value, (int, float))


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


def _resolve_subscription_id(
    identifier: SubscriptionId | SubscriptionIdObject | Mapping[str, Any],
    error_message: str,
) -> SubscriptionId:
    """Extract and validate a subscription ID from a primitive or mapping."""
    if isinstance(identifier, Mapping):
        raw_id = identifier.get("id")
    else:
        raw_id = identifier

    if not _is_valid_id(raw_id):
        raise ValueError(error_message)

    return raw_id


def _resolve_id_and_payload(
    identifier: SubscriptionId | Mapping[str, Any],
    payload: Mapping[str, Any] | None,
    id_error_message: str,
) -> tuple[SubscriptionId, Mapping[str, Any] | None]:
    """Resolve subscription ID and payload when identifier may be an ID or mapping with ID."""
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


class Subscription:
    """Subscription management endpoints for the Paymish API."""

    _SUBSCRIPTION_ENDPOINT = "/api/payment-service/external/v1/subscription"
    _ALL_SUBSCRIPTIONS_ENDPOINT = "/api/payment-service/external/v1/subscription/all"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def _subscription_path(self, subscription_id: SubscriptionId) -> str:
        encoded_id = quote(str(subscription_id), safe="")
        return f"{self._SUBSCRIPTION_ENDPOINT}/{encoded_id}"

    def get_all_subscriptions(
        self,
        params: GetAllSubscriptionsParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of all subscriptions with optional query filters.

        GET /api/payment-service/external/v1/subscription/all
        """
        query_string = _encode_query(params)
        endpoint = (
            f"{self._ALL_SUBSCRIPTIONS_ENDPOINT}?{query_string}"
            if query_string
            else self._ALL_SUBSCRIPTIONS_ENDPOINT
        )
        return self._client.request("GET", endpoint, body=None, options=options)

    def create_subscription(
        self,
        payload: CreateSubscriptionPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a new subscription.

        POST /api/payment-service/external/v1/subscription
        """
        if (
            not isinstance(payload, Mapping)
            or not _is_valid_id(payload.get("planId"))
            or not payload.get("planName")
            or not payload.get("customerId")
            or not _is_valid_number(payload.get("amount"))
            or not payload.get("nextPaymentDate")
            or not payload.get("startDate")
            or not payload.get("subscriptionCode")
            or not _is_valid_number(payload.get("paymentCount"))
            or not payload.get("interval")
            or not payload.get("status")
        ):
            raise ValueError(
                "Invalid payload: 'planId', 'planName', 'customerId', 'amount', 'nextPaymentDate', "
                "'startDate', 'subscriptionCode', 'paymentCount', 'interval', and 'status' are "
                "required."
            )

        return self._client.request(
            "POST",
            self._SUBSCRIPTION_ENDPOINT,
            body=dict(payload),
            options=options,
        )

    def get_subscription_by_id(
        self,
        identifier: SubscriptionId | SubscriptionIdObject | Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a subscription by its unique ID.

        GET /api/payment-service/external/v1/subscription/{id}
        """
        subscription_id = _resolve_subscription_id(
            identifier,
            "Invalid parameter: 'id' is required to retrieve a subscription.",
        )
        return self._client.request(
            "GET",
            self._subscription_path(subscription_id),
            body=None,
            options=options,
        )

    def update_subscription(
        self,
        identifier: SubscriptionId | UpdateSubscriptionPayload | Mapping[str, Any],
        payload: UpdateSubscriptionPayload | Mapping[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update an existing subscription by ID.

        PUT /api/payment-service/external/v1/subscription/{id}
        """
        subscription_id, resolved_payload = _resolve_id_and_payload(
            identifier,
            payload,
            "Invalid parameter: 'id' is required to update a subscription.",
        )

        if not isinstance(resolved_payload, Mapping):
            raise ValueError("Invalid payload: Update payload is required.")

        return self._client.request(
            "PUT",
            self._subscription_path(subscription_id),
            body=dict(resolved_payload),
            options=options,
        )

    def delete_subscription(
        self,
        identifier: SubscriptionId | SubscriptionIdObject | Mapping[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Delete a subscription by its unique ID.

        DELETE /api/payment-service/external/v1/subscription/{id}
        """
        subscription_id = _resolve_subscription_id(
            identifier,
            "Invalid parameter: 'id' is required to delete a subscription.",
        )
        return self._client.request(
            "DELETE",
            self._subscription_path(subscription_id),
            body=None,
            options=options,
        )
