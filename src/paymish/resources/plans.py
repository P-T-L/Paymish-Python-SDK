from collections.abc import Mapping
from typing import Any, TypedDict
from urllib.parse import quote, urlencode

from ..client import HttpClient

PlanId = int | str
PlanComparisonType = str


class CreatePlanPayload(TypedDict):
    businessId: int
    planName: str
    planDescription: str
    planAmount: int | float
    interval: str
    maxNoOfPayment: int
    isSubscriptionPageForThisPlan: bool


class GetPlansParams(TypedDict, total=False):
    status: str
    interval: str
    noOfSubscriptions: int
    noOfSubscriptionType: PlanComparisonType
    amount: int | float
    amountType: PlanComparisonType
    revenueAmount: int | float
    revenueType: PlanComparisonType
    searchPlanText: str
    startDate: str
    endDate: str
    limit: int
    page: int


class PlanIdentifierObject(TypedDict, total=False):
    planId: PlanId
    id: PlanId


class UpdatePlanDetailsPayload(TypedDict):
    planId: int
    planName: str
    planDescription: str
    planAmount: int | float
    interval: str
    maxNoOfPayment: int


class DeletePlanPayload(TypedDict):
    planId: int
    status: str


class ListTransactionPlansParams(TypedDict, total=False):
    page: int
    limit: int
    search: str


class PlanRecord(TypedDict, total=False):
    id: PlanId
    planId: PlanId
    businessId: int
    planName: str
    planDescription: str
    planAmount: int | float
    interval: str
    maxNoOfPayment: int
    isSubscriptionPageForThisPlan: bool
    status: str


def _is_valid_plan_id(value: Any) -> bool:
    """Return True if value is a non-None, non-bool, non-empty plan ID."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return True


def _is_valid_number(value: Any) -> bool:
    """Return True if value is an int or float (excluding bool)."""
    return not isinstance(value, bool) and isinstance(value, (int, float))


def _build_filtered_query(params: Mapping[str, Any] | None) -> str:
    """Build a URL-encoded query string from non-None, non-empty parameter values."""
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


class Plans:
    """Payment plan endpoints for the Paymish API."""

    _CREATE_PLAN_ENDPOINT = "/api/payment-service/external/v1/plans/create-plan"
    _GET_PLANS_ENDPOINT = "/api/payment-service/external/v1/plans/get-plans"
    _GET_PLAN_DETAILS_ENDPOINT = "/api/payment-service/external/v1/plans/get-plan-details"
    _UPDATE_PLAN_DETAILS_ENDPOINT = "/api/payment-service/external/v1/plans/update-plan-details"
    _DELETE_PLAN_ENDPOINT = "/api/payment-service/external/v1/plans/delete-plan"
    _TX_SERVICE_PLANS_ENDPOINT = "/api/transaction-service/external/v1/plans"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def create_plan(
        self,
        payload: CreatePlanPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a new payment plan.

        POST /api/payment-service/external/v1/plans/create-plan
        """
        if (
            not isinstance(payload, dict)
            or not _is_valid_plan_id(payload.get("businessId"))
            or not payload.get("planName")
            or not payload.get("planDescription")
            or not _is_valid_number(payload.get("planAmount"))
            or not payload.get("interval")
            or not _is_valid_number(payload.get("maxNoOfPayment"))
            or not isinstance(payload.get("isSubscriptionPageForThisPlan"), bool)
        ):
            raise ValueError(
                "Invalid payload: 'businessId', 'planName', 'planDescription', 'planAmount', "
                "'interval', 'maxNoOfPayment', and 'isSubscriptionPageForThisPlan' are required."
            )

        request_payload: dict[str, Any] = {
            "businessId": payload["businessId"],
            "planName": payload["planName"],
            "planDescription": payload["planDescription"],
            "planAmount": payload["planAmount"],
            "interval": payload["interval"],
            "maxNoOfPayment": payload["maxNoOfPayment"],
            "isSubscriptionPageForThisPlan": payload["isSubscriptionPageForThisPlan"],
        }

        return self._client.request(
            "POST",
            self._CREATE_PLAN_ENDPOINT,
            body=request_payload,
            options=options,
        )

    def get_plans(
        self,
        params: GetPlansParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of payment plans with optional filters.

        GET /api/payment-service/external/v1/plans/get-plans
        """
        query_string = _build_filtered_query(params)
        endpoint = (
            f"{self._GET_PLANS_ENDPOINT}?{query_string}"
            if query_string
            else self._GET_PLANS_ENDPOINT
        )
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_plan_details(
        self,
        identifier: PlanId | PlanIdentifierObject,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve detailed information for a specific payment plan.

        GET /api/payment-service/external/v1/plans/get-plan-details
        """
        if isinstance(identifier, dict):
            plan_id = (
                identifier.get("planId")
                if identifier.get("planId") is not None
                else identifier.get("id")
            )
        else:
            plan_id = identifier

        if not _is_valid_plan_id(plan_id):
            raise ValueError("Invalid parameter: 'planId' is required to retrieve plan details.")

        encoded_id = quote(str(plan_id), safe="")
        endpoint = f"{self._GET_PLAN_DETAILS_ENDPOINT}?planId={encoded_id}"
        return self._client.request("GET", endpoint, body=None, options=options)

    def update_plan_details(
        self,
        payload: UpdatePlanDetailsPayload,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update details for an existing payment plan.

        PUT /api/payment-service/external/v1/plans/update-plan-details
        """
        if (
            not isinstance(payload, dict)
            or not _is_valid_plan_id(payload.get("planId"))
            or not payload.get("planName")
            or not payload.get("planDescription")
            or not _is_valid_number(payload.get("planAmount"))
            or not payload.get("interval")
            or not _is_valid_number(payload.get("maxNoOfPayment"))
        ):
            raise ValueError(
                "Invalid payload: 'planId', 'planName', 'planDescription', 'planAmount', "
                "'interval', and 'maxNoOfPayment' are required."
            )

        request_payload: dict[str, Any] = {
            "planId": payload["planId"],
            "planName": payload["planName"],
            "planDescription": payload["planDescription"],
            "planAmount": payload["planAmount"],
            "interval": payload["interval"],
            "maxNoOfPayment": payload["maxNoOfPayment"],
        }

        return self._client.request(
            "PUT",
            self._UPDATE_PLAN_DETAILS_ENDPOINT,
            body=request_payload,
            options=options,
        )

    def delete_plan(
        self,
        payload: DeletePlanPayload,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Delete or update the status of an existing payment plan.

        POST /api/payment-service/external/v1/plans/delete-plan
        """
        if (
            not isinstance(payload, dict)
            or not _is_valid_plan_id(payload.get("planId"))
            or not payload.get("status")
        ):
            raise ValueError("Invalid payload: 'planId' and 'status' are required.")

        request_payload: dict[str, Any] = {
            "planId": payload["planId"],
            "status": payload["status"],
        }

        return self._client.request(
            "POST",
            self._DELETE_PLAN_ENDPOINT,
            body=request_payload,
            options=options,
        )

    def list_plans_transaction_service(
        self,
        params: ListTransactionPlansParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a list of payment plans via the transaction service.

        GET /api/transaction-service/external/v1/plans
        """
        query_string = _build_filtered_query(params)
        endpoint = (
            f"{self._TX_SERVICE_PLANS_ENDPOINT}?{query_string}"
            if query_string
            else self._TX_SERVICE_PLANS_ENDPOINT
        )
        return self._client.request("GET", endpoint, body=None, options=options)

    def create_plan_transaction_service(
        self,
        payload: dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a new payment plan via the transaction service.

        POST /api/transaction-service/external/v1/plans
        """
        body = payload if isinstance(payload, dict) else {}
        return self._client.request(
            "POST",
            self._TX_SERVICE_PLANS_ENDPOINT,
            body=body,
            options=options,
        )
