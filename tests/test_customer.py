from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.customer import CreateCustomerPayload, Customer, UpdateCustomerPayload


class TestCustomerResource:
    def test_create_customer_sends_post_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": 42}}
        customer = Customer(client)
        payload: CreateCustomerPayload = {
            "email": "ada@example.com",
            "firstName": "Ada",
            "lastName": "Lovelace",
            "phoneNumber": "+2348000000000",
            "countryId": 1,
        }

        result = customer.create_customer(payload, options={"idempotency_key": "idem_cust_1"})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/customer-service/external/v1/create",
            body=payload,
            options={"idempotency_key": "idem_cust_1"},
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {
                "email": "ada@example.com",
                "firstName": "Ada",
                "lastName": "Lovelace",
                "phoneNumber": "123",
            },
            {
                "email": "",
                "firstName": "Ada",
                "lastName": "Lovelace",
                "phoneNumber": "123",
                "countryId": 1,
            },
        ],
    )
    def test_create_customer_requires_mandatory_fields(
        self, bad_payload: dict[str, object]
    ) -> None:
        client = MagicMock(spec=HttpClient)
        customer = Customer(client)

        with pytest.raises(ValueError, match="countryId"):
            customer.create_customer(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_update_customer_sends_put_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        customer = Customer(client)
        payload: UpdateCustomerPayload = {"customerReference": "CUS_123", "firstName": "Updated"}

        customer.update_customer(payload)

        client.request.assert_called_once_with(
            "PUT",
            "/api/customer-service/external/v1/customer-update",
            body=payload,
            options=None,
        )

    def test_update_customer_requires_customer_reference(self) -> None:
        client = MagicMock(spec=HttpClient)
        customer = Customer(client)

        with pytest.raises(ValueError, match="customerReference"):
            customer.update_customer({"firstName": "NoRef"})  # type: ignore[typeddict-item]

        client.request.assert_not_called()

    def test_list_customers_applies_defaults_and_filters_none(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        customer = Customer(client)

        customer.list_customers({"page": 2, "search": "ada", "limit": None})

        client.request.assert_called_once_with(
            "GET",
            "/api/customer-service/external/v1/list?page=2&search=ada",
            body=None,
            options=None,
        )

    def test_blacklist_customer_accepts_false_and_true(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        customer = Customer(client)

        customer.blacklist_customer({"customerReference": "CUS_123", "isBlackListed": False})

        client.request.assert_called_once_with(
            "PUT",
            "/api/customer-service/external/v1/black-listed",
            body={"customerReference": "CUS_123", "isBlackListed": False},
            options=None,
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {"customerReference": "CUS_123"},
            {"customerReference": "CUS_123", "isBlackListed": "false"},
            {"isBlackListed": True},
        ],
    )
    def test_blacklist_customer_validates_fields(self, bad_payload: dict[str, object]) -> None:
        client = MagicMock(spec=HttpClient)
        customer = Customer(client)

        with pytest.raises(ValueError, match="isBlackListed"):
            customer.blacklist_customer(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    @pytest.mark.parametrize(
        "identifier,expected_id",
        [
            (101, 101),
            ("202", 202),
            ({"customerId": 303}, 303),
            ({"id": "404"}, 404),
            ({"customerReference": "505"}, 505),
        ],
    )
    def test_get_customer_by_id_accepts_valid_identifiers(
        self, identifier: object, expected_id: int
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": expected_id}}
        customer = Customer(client)

        customer.get_customer_by_id(identifier)  # type: ignore[arg-type]

        client.request.assert_called_once_with(
            "GET",
            f"/api/customer-service/external/v1/get-customer-by-id?customerId={expected_id}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_id", [None, "", "   ", "abc", True, False, 1.5, {}])
    def test_get_customer_by_id_rejects_invalid_identifiers(self, bad_id: object) -> None:
        client = MagicMock(spec=HttpClient)
        customer = Customer(client)

        with pytest.raises(ValueError, match="customerId"):
            customer.get_customer_by_id(bad_id)  # type: ignore[arg-type]

        client.request.assert_not_called()
