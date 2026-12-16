from typing import Any
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.plans import Plans, UpdatePlanDetailsPayload


class TestPlansResource:
    def test_create_plan_sends_post_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": 1}}
        plans = Plans(client)
        payload: dict[str, Any] = {
            "businessId": 10,
            "planName": "Pro Monthly",
            "planDescription": "Monthly access to Pro features",
            "planAmount": 9900,
            "interval": "monthly",
            "maxNoOfPayment": 12,
            "isSubscriptionPageForThisPlan": True,
            "extraFieldIgnored": "should_not_be_sent",
        }

        result = plans.create_plan(payload, options={"idempotency_key": "idem_plan_1"})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/payment-service/external/v1/plans/create-plan",
            body={
                "businessId": 10,
                "planName": "Pro Monthly",
                "planDescription": "Monthly access to Pro features",
                "planAmount": 9900,
                "interval": "monthly",
                "maxNoOfPayment": 12,
                "isSubscriptionPageForThisPlan": True,
            },
            options={"idempotency_key": "idem_plan_1"},
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"businessId": 10, "planName": "Pro"},
            {
                "businessId": 10,
                "planName": "Pro",
                "planDescription": "Desc",
                "planAmount": 9900,
                "interval": "monthly",
                "maxNoOfPayment": 12,
                "isSubscriptionPageForThisPlan": "yes",
            },
            {
                "businessId": 10,
                "planName": "Pro",
                "planDescription": "Desc",
                "planAmount": True,
                "interval": "monthly",
                "maxNoOfPayment": 12,
                "isSubscriptionPageForThisPlan": False,
            },
            None,
        ],
    )
    def test_create_plan_validates_required_fields(self, bad_payload: object) -> None:
        client = MagicMock(spec=HttpClient)
        plans = Plans(client)

        with pytest.raises(ValueError, match="businessId.*isSubscriptionPageForThisPlan"):
            plans.create_plan(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_get_plans_omits_query_when_empty(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        plans = Plans(client)

        plans.get_plans()

        client.request.assert_called_once_with(
            "GET",
            "/api/payment-service/external/v1/plans/get-plans",
            body=None,
            options=None,
        )

    def test_get_plans_encodes_non_empty_filters(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        plans = Plans(client)

        plans.get_plans(
            {
                "status": "active",
                "interval": "monthly",
                "searchPlanText": "",
                "endDate": None,
                "page": 2,
                "limit": 15,
            }
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/payment-service/external/v1/plans/get-plans?status=active&interval=monthly&page=2&limit=15",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize(
        "identifier,expected_segment",
        [
            (55, "55"),
            ("pln_66", "pln_66"),
            ({"planId": 77}, "77"),
            ({"id": "pln_88"}, "pln_88"),
        ],
    )
    def test_get_plan_details_accepts_valid_identifiers(
        self, identifier: object, expected_segment: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        plans = Plans(client)

        plans.get_plan_details(identifier)  # type: ignore[arg-type]

        client.request.assert_called_once_with(
            "GET",
            f"/api/payment-service/external/v1/plans/get-plan-details?planId={expected_segment}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_id", [None, "", "   ", False, {}])
    def test_get_plan_details_rejects_missing_id(self, bad_id: object) -> None:
        client = MagicMock(spec=HttpClient)
        plans = Plans(client)

        with pytest.raises(ValueError, match="planId"):
            plans.get_plan_details(bad_id)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_update_plan_details_sends_put_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        plans = Plans(client)
        payload: UpdatePlanDetailsPayload = {
            "planId": 55,
            "planName": "Pro Annual",
            "planDescription": "Annual subscription",
            "planAmount": 99000,
            "interval": "annually",
            "maxNoOfPayment": 5,
        }

        plans.update_plan_details(payload)

        client.request.assert_called_once_with(
            "PUT",
            "/api/payment-service/external/v1/plans/update-plan-details",
            body=payload,
            options=None,
        )

    def test_update_plan_details_validates_required_fields(self) -> None:
        client = MagicMock(spec=HttpClient)
        plans = Plans(client)

        with pytest.raises(ValueError, match="planId.*maxNoOfPayment"):
            plans.update_plan_details({"planId": 55, "planName": "Incomplete"})  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_delete_plan_sends_post_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        plans = Plans(client)

        plans.delete_plan({"planId": 55, "status": "archived"})

        client.request.assert_called_once_with(
            "POST",
            "/api/payment-service/external/v1/plans/delete-plan",
            body={"planId": 55, "status": "archived"},
            options=None,
        )

    @pytest.mark.parametrize("bad_payload", [{}, {"planId": 55}, {"status": "archived"}])
    def test_delete_plan_validates_required_fields(self, bad_payload: dict[str, object]) -> None:
        client = MagicMock(spec=HttpClient)
        plans = Plans(client)

        with pytest.raises(ValueError, match="planId.*status"):
            plans.delete_plan(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_transaction_service_plans_endpoints(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        plans = Plans(client)

        plans.list_plans_transaction_service({"page": 1, "search": "starter"})
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/plans?page=1&search=starter",
            body=None,
            options=None,
        )

        plans.create_plan_transaction_service({"name": "Starter Plan"})
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/plans",
            body={"name": "Starter Plan"},
            options=None,
        )
