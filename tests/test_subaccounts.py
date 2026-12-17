from typing import Any
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.subaccounts import Subaccounts


class TestSubaccountsResource:
    def test_create_subaccount_sends_post_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": 1}}
        subaccounts = Subaccounts(client)
        payload: dict[str, Any] = {
            "business_name": "Naija Goods Ltd",
            "account_number": "0123456789",
            "percentage_charge": 5.5,
            "currency": "NGN",
            "bank": 4,
            "account_name": "Naija Goods Operations",
        }

        result = subaccounts.create_subaccount(payload, options={"idempotency_key": "idem_sub_1"})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/transaction-service/external/v1/subaccounts/",
            body=payload,
            options={"idempotency_key": "idem_sub_1"},
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"business_name": "Naija Goods", "account_number": "0123456789"},
            {
                "business_name": "Naija Goods",
                "account_number": "0123456789",
                "percentage_charge": True,
                "currency": "NGN",
                "bank": 4,
                "account_name": "Naija Goods",
            },
        ],
    )
    def test_create_subaccount_validates_required_fields(self, bad_payload: dict[str, Any]) -> None:
        client = MagicMock(spec=HttpClient)
        subaccounts = Subaccounts(client)

        with pytest.raises(
            ValueError,
            match="business_name.*account_number.*percentage_charge.*currency.*bank.*account_name",
        ):
            subaccounts.create_subaccount(bad_payload)

        client.request.assert_not_called()

    def test_get_all_subaccounts_encodes_required_and_optional_params(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        subaccounts = Subaccounts(client)

        subaccounts.get_all_subaccounts(
            {
                "page": 1,
                "limit": 20,
                "sort": "asc",
                "sortKey": "createdAt",
                "searchString": "Naija",
            }
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/subaccounts/all?page=1&limit=20&sort=asc&sortKey=createdAt&searchString=Naija",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize(
        "bad_params",
        [
            {},
            {"page": 1, "limit": 20, "sort": "asc"},
            {"page": 1, "limit": 20, "sort": "asc", "sortKey": ""},
            {"page": True, "limit": 20, "sort": "asc", "sortKey": "id"},
        ],
    )
    def test_get_all_subaccounts_requires_page_limit_sort_and_sort_key(
        self, bad_params: dict[str, Any]
    ) -> None:
        client = MagicMock(spec=HttpClient)
        subaccounts = Subaccounts(client)

        with pytest.raises(ValueError, match="page.*limit.*sort.*sortKey"):
            subaccounts.get_all_subaccounts(bad_params)

        client.request.assert_not_called()

    @pytest.mark.parametrize(
        "identifier,expected_segment",
        [
            (11, "11"),
            ("sub_22", "sub_22"),
            ({"id": 33}, "33"),
            ({"id": "sub_44"}, "sub_44"),
        ],
    )
    def test_get_and_delete_subaccount_accept_identifier(
        self, identifier: Any, expected_segment: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        subaccounts = Subaccounts(client)

        subaccounts.get_subaccount_by_id(identifier)
        client.request.assert_called_with(
            "GET",
            f"/api/transaction-service/external/v1/subaccounts/{expected_segment}",
            body=None,
            options=None,
        )

        subaccounts.delete_subaccount(identifier)
        client.request.assert_called_with(
            "DELETE",
            f"/api/transaction-service/external/v1/subaccounts/{expected_segment}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_id", ["", "   ", None, False, {}])
    def test_get_and_delete_subaccount_reject_invalid_id(self, bad_id: Any) -> None:
        client = MagicMock(spec=HttpClient)
        subaccounts = Subaccounts(client)

        with pytest.raises(ValueError, match="id"):
            subaccounts.get_subaccount_by_id(bad_id)

        with pytest.raises(ValueError, match="id"):
            subaccounts.delete_subaccount(bad_id)

        client.request.assert_not_called()

    def test_update_subaccount_supports_separate_or_combined_id(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        subaccounts = Subaccounts(client)

        subaccounts.update_subaccount(11, {"percentage_charge": 7.5, "active": True})
        client.request.assert_called_with(
            "PUT",
            "/api/transaction-service/external/v1/subaccounts/11",
            body={"percentage_charge": 7.5, "active": True},
            options=None,
        )

        subaccounts.update_subaccount({"id": 11, "migrate": True})
        client.request.assert_called_with(
            "PUT",
            "/api/transaction-service/external/v1/subaccounts/11",
            body={"id": 11, "migrate": True},
            options=None,
        )
