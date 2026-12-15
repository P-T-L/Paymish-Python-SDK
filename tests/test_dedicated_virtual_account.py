from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.dedicated_virtual_account import (
    AssignDedicatedAccountPayload,
    DedicatedVirtualAccount,
)


class TestDedicatedVirtualAccountResource:
    def test_create_account_sends_post_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": "dva_1"}}
        dva = DedicatedVirtualAccount(client)
        payload = {"customerId": 12, "preferred_bank": "wema-bank"}

        result = dva.create_account(payload, options={"idempotency_key": "idem_dva_1"})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/transaction-service/external/v1/dedicated-virtual-accounts",
            body=payload,
            options={"idempotency_key": "idem_dva_1"},
        )

    @pytest.mark.parametrize("bad_payload", [None, {}, "not-a-dict", []])
    def test_create_account_rejects_empty_or_invalid_payload(self, bad_payload: object) -> None:
        client = MagicMock(spec=HttpClient)
        dva = DedicatedVirtualAccount(client)

        with pytest.raises(ValueError, match="payload"):
            dva.create_account(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_list_accounts_applies_defaults_and_filters_none(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        dva = DedicatedVirtualAccount(client)

        dva.list_accounts({"page": 3, "search": "cust_9", "limit": None})

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/dedicated-virtual-accounts?page=3&search=cust_9",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize(
        "identifier,expected_segment",
        [
            (42, "42"),
            ("cust_99", "cust_99"),
            ({"customerId": 77}, "77"),
            ({"id": "acc_88"}, "acc_88"),
        ],
    )
    def test_get_account_by_customer_id_accepts_valid_identifiers(
        self, identifier: object, expected_segment: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        dva = DedicatedVirtualAccount(client)

        dva.get_account_by_customer_id(identifier)  # type: ignore[arg-type]

        client.request.assert_called_once_with(
            "GET",
            f"/api/transaction-service/external/v1/dedicated-virtual-accounts/{expected_segment}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_id", [None, "", "   ", False, {}])
    def test_get_account_by_customer_id_rejects_missing_identifier(self, bad_id: object) -> None:
        client = MagicMock(spec=HttpClient)
        dva = DedicatedVirtualAccount(client)

        with pytest.raises(ValueError, match="customerId"):
            dva.get_account_by_customer_id(bad_id)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_update_account_by_customer_id_sends_put_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        dva = DedicatedVirtualAccount(client)
        payload = {"active": False}

        dva.update_account_by_customer_id({"customerId": 15}, payload)

        client.request.assert_called_once_with(
            "PUT",
            "/api/transaction-service/external/v1/dedicated-virtual-accounts/15",
            body=payload,
            options=None,
        )

    def test_update_account_by_customer_id_requires_non_empty_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        dva = DedicatedVirtualAccount(client)

        with pytest.raises(ValueError, match="payload"):
            dva.update_account_by_customer_id(15, {})

        client.request.assert_not_called()

    def test_requery_account_sends_query_params(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        dva = DedicatedVirtualAccount(client)

        dva.requery_account(
            {
                "account_number": "9900112233",
                "provider_slug": "wema-bank",
                "date": "2026-12-15",
            }
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/dedicated-virtual-accounts/requery?account_number=9900112233&provider_slug=wema-bank&date=2026-12-15",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize(
        "bad_params",
        [
            {},
            {"account_number": "9900112233"},
            {"provider_slug": "wema-bank"},
        ],
    )
    def test_requery_account_requires_account_number_and_provider_slug(
        self, bad_params: dict[str, str]
    ) -> None:
        client = MagicMock(spec=HttpClient)
        dva = DedicatedVirtualAccount(client)

        with pytest.raises(ValueError, match="account_number.*provider_slug"):
            dva.requery_account(bad_params)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_assign_account_sends_post_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        dva = DedicatedVirtualAccount(client)
        payload: AssignDedicatedAccountPayload = {
            "first_name": "Chidi",
            "last_name": "Okafor",
            "email": "chidi@example.com",
            "phone": "+2348011112222",
        }

        dva.assign_account(payload)

        client.request.assert_called_once_with(
            "POST",
            "/api/transaction-service/external/v1/dedicated-virtual-accounts/assign",
            body=payload,
            options=None,
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"first_name": "Chidi", "last_name": "Okafor", "email": "chidi@example.com"},
            {"first_name": "", "last_name": "Okafor", "email": "chidi@example.com", "phone": "123"},
        ],
    )
    def test_assign_account_requires_mandatory_fields(self, bad_payload: dict[str, str]) -> None:
        client = MagicMock(spec=HttpClient)
        dva = DedicatedVirtualAccount(client)

        with pytest.raises(ValueError, match="email.*first_name.*last_name.*phone"):
            dva.assign_account(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()
