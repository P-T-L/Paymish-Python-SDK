from typing import Any
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.subscription import Subscription


class TestSubscriptionResource:
    def test_get_all_subscriptions_omits_query_when_empty(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        subscription = Subscription(client)

        subscription.get_all_subscriptions()

        client.request.assert_called_once_with(
            "GET",
            "/api/payment-service/external/v1/subscription/all",
            body=None,
            options=None,
        )

    def test_get_all_subscriptions_encodes_filters_and_skips_empty_values(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        subscription = Subscription(client)

        subscription.get_all_subscriptions(
            {
                "page": 1,
                "limit": 20,
                "status": "active",
                "amount": 5000,
                "name": "",
                "expiry_end": None,
                "order": "desc",
            }
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/payment-service/external/v1/subscription/all?page=1&limit=20&status=active&amount=5000&order=desc",
            body=None,
            options=None,
        )

    def test_create_subscription_sends_post_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": 1}}
        subscription = Subscription(client)
        payload: dict[str, Any] = {
            "planId": 10,
            "planName": "Starter Monthly",
            "customerId": "CUS_123",
            "amount": 2500,
            "nextPaymentDate": "2027-01-17",
            "startDate": "2026-12-17",
            "subscriptionCode": "SUB_999",
            "paymentCount": 1,
            "interval": "monthly",
            "status": "active",
        }

        result = subscription.create_subscription(
            payload, options={"idempotency_key": "idem_sub_1"}
        )

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/payment-service/external/v1/subscription",
            body=payload,
            options={"idempotency_key": "idem_sub_1"},
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"planId": 10, "planName": "Starter"},
            {
                "planId": 10,
                "planName": "Starter",
                "customerId": "CUS_123",
                "amount": True,
                "nextPaymentDate": "2027-01-17",
                "startDate": "2026-12-17",
                "subscriptionCode": "SUB_999",
                "paymentCount": 1,
                "interval": "monthly",
                "status": "active",
            },
        ],
    )
    def test_create_subscription_validates_required_fields(
        self, bad_payload: dict[str, Any]
    ) -> None:
        client = MagicMock(spec=HttpClient)
        subscription = Subscription(client)

        with pytest.raises(ValueError, match="planId.*status"):
            subscription.create_subscription(bad_payload)

        client.request.assert_not_called()

    @pytest.mark.parametrize(
        "identifier,expected_segment",
        [
            (101, "101"),
            ("sub_202", "sub_202"),
            ({"id": 303}, "303"),
            ({"id": "sub_404"}, "sub_404"),
        ],
    )
    def test_get_and_delete_subscription_accept_identifier(
        self, identifier: Any, expected_segment: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        subscription = Subscription(client)

        subscription.get_subscription_by_id(identifier)
        client.request.assert_called_with(
            "GET",
            f"/api/payment-service/external/v1/subscription/{expected_segment}",
            body=None,
            options=None,
        )

        subscription.delete_subscription(identifier)
        client.request.assert_called_with(
            "DELETE",
            f"/api/payment-service/external/v1/subscription/{expected_segment}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_id", ["", "   ", None, False, {}])
    def test_get_and_delete_subscription_reject_invalid_id(self, bad_id: Any) -> None:
        client = MagicMock(spec=HttpClient)
        subscription = Subscription(client)

        with pytest.raises(ValueError, match="id"):
            subscription.get_subscription_by_id(bad_id)

        with pytest.raises(ValueError, match="id"):
            subscription.delete_subscription(bad_id)

        client.request.assert_not_called()

    def test_update_subscription_supports_separate_or_combined_id(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        subscription = Subscription(client)

        subscription.update_subscription(101, {"status": "paused"})
        client.request.assert_called_with(
            "PUT",
            "/api/payment-service/external/v1/subscription/101",
            body={"status": "paused"},
            options=None,
        )

        subscription.update_subscription({"id": 101, "status": "active"})
        client.request.assert_called_with(
            "PUT",
            "/api/payment-service/external/v1/subscription/101",
            body={"id": 101, "status": "active"},
            options=None,
        )
