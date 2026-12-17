from typing import Any
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.utility import Utility


class TestUtilityResource:
    def test_fetch_biller_groups_with_and_without_params(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        utility = Utility(client)

        utility.fetch_biller_groups()
        client.request.assert_called_with(
            "GET",
            "/api/payment-service/external/v1/utility/biller-groups",
            body=None,
            options=None,
        )

        utility.fetch_biller_groups({"isLive": True, "ignored": ""})
        client.request.assert_called_with(
            "GET",
            "/api/payment-service/external/v1/utility/biller-groups?isLive=true",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize(
        "group_id,expected_segment",
        [
            (0, "0"),
            (5, "5"),
            ("grp_power", "grp_power"),
            ("grp/cable", "grp%2Fcable"),
        ],
    )
    def test_fetch_billers_by_group_id_encodes_id(
        self, group_id: Any, expected_segment: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        utility = Utility(client)

        utility.fetch_billers_by_group_id(group_id)

        client.request.assert_called_once_with(
            "GET",
            f"/api/payment-service/external/v1/utility/billers/group/{expected_segment}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_id", ["", "   ", None, False])
    def test_fetch_billers_by_group_id_rejects_invalid_id(self, bad_id: Any) -> None:
        client = MagicMock(spec=HttpClient)
        utility = Utility(client)

        with pytest.raises(ValueError, match="groupId"):
            utility.fetch_billers_by_group_id(bad_id)

        client.request.assert_not_called()

    def test_fetch_packages_by_biller_id_and_rejects_invalid_id(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        utility = Utility(client)

        utility.fetch_packages_by_biller_id("ikedc_prepaid")
        client.request.assert_called_once_with(
            "GET",
            "/api/payment-service/external/v1/utility/packages/biller/ikedc_prepaid",
            body=None,
            options=None,
        )

        with pytest.raises(ValueError, match="billerId"):
            utility.fetch_packages_by_biller_id("")

    def test_customer_lookup_and_process_payment_send_payloads(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        utility = Utility(client)

        lookup_payload = {
            "customerId": "04123456789",
            "billerId": 12,
            "productName": "IKEDC Prepaid",
        }
        utility.customer_lookup(lookup_payload)
        client.request.assert_called_with(
            "POST",
            "/api/payment-service/external/v1/utility/transactions/customer-lookup",
            body=lookup_payload,
            options=None,
        )

        payment_payload = {
            "paymentReference": "UTL_PAY_001",
            "customerId": "04123456789",
            "packageSlug": "ikedc-5000",
            "channel": "card",
            "amount": 5000,
        }
        utility.process_payment(payment_payload, options={"idempotency_key": "idem_utl_1"})
        client.request.assert_called_with(
            "POST",
            "/api/payment-service/external/v1/utility/transactions/process-payment",
            body=payment_payload,
            options={"idempotency_key": "idem_utl_1"},
        )

    def test_payment_lookup_encodes_reference_and_validates_required_field(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"status": "successful"}}
        utility = Utility(client)

        utility.payment_lookup({"paymentReference": "UTL_PAY_001"})
        client.request.assert_called_once_with(
            "GET",
            "/api/payment-service/external/v1/utility/transactions/payment-lookup?paymentReference=UTL_PAY_001",
            body=None,
            options=None,
        )

        with pytest.raises(ValueError, match="paymentReference"):
            utility.payment_lookup({"paymentReference": "   "})
