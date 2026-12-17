from typing import Any
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.transaction_customer import TransactionCustomer


class TestTransactionCustomerResource:
    def test_list_customers_omits_query_when_empty(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        customers = TransactionCustomer(client)

        customers.list_customers()

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/customers",
            body=None,
            options=None,
        )

    def test_list_customers_encodes_query_params(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        customers = TransactionCustomer(client)

        customers.list_customers({"page": 1, "limit": 20, "search": "Ada", "extra": None})

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/customers?page=1&limit=20&search=Ada",
            body=None,
            options=None,
        )

    def test_create_customer_sends_post_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": 1}}
        customers = TransactionCustomer(client)
        payload = {
            "email": "ada@example.com",
            "firstName": "Ada",
            "lastName": "Lovelace",
        }

        result = customers.create_customer(payload, options={"idempotency_key": "idem_tx_cust_1"})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/transaction-service/external/v1/customers",
            body=payload,
            options={"idempotency_key": "idem_tx_cust_1"},
        )

    @pytest.mark.parametrize("bad_payload", [None, "not-a-mapping", 42])
    def test_create_customer_rejects_non_mapping_payload(self, bad_payload: Any) -> None:
        client = MagicMock(spec=HttpClient)
        customers = TransactionCustomer(client)

        with pytest.raises(ValueError, match="payload"):
            customers.create_customer(bad_payload)

        client.request.assert_not_called()

    @pytest.mark.parametrize(
        "identifier,expected_segment",
        [
            (15, "15"),
            ("cus_tx_20", "cus_tx_20"),
            ({"id": 25}, "25"),
            ({"customerId": "cus_tx_30"}, "cus_tx_30"),
        ],
    )
    def test_get_customer_by_id_accepts_identifier(
        self, identifier: Any, expected_segment: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": identifier}}
        customers = TransactionCustomer(client)

        customers.get_customer_by_id(identifier)

        client.request.assert_called_once_with(
            "GET",
            f"/api/transaction-service/external/v1/customers/{expected_segment}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_id", ["", "   ", None, False, {}])
    def test_get_customer_by_id_rejects_missing_id(self, bad_id: Any) -> None:
        client = MagicMock(spec=HttpClient)
        customers = TransactionCustomer(client)

        with pytest.raises(ValueError, match="customerId"):
            customers.get_customer_by_id(bad_id)

        client.request.assert_not_called()

    def test_update_customer_sends_put_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": 15}}
        customers = TransactionCustomer(client)

        customers.update_customer({"customerId": 15}, {"phoneNumber": "+2348000000000"})

        client.request.assert_called_once_with(
            "PUT",
            "/api/transaction-service/external/v1/customers/15",
            body={"phoneNumber": "+2348000000000"},
            options=None,
        )

    def test_update_customer_validates_identifier_and_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        customers = TransactionCustomer(client)

        with pytest.raises(ValueError, match="customerId"):
            customers.update_customer("", {"phoneNumber": "+2348000000000"})

        with pytest.raises(ValueError, match="payload"):
            customers.update_customer(15, None)  # type: ignore[arg-type]

        client.request.assert_not_called()
