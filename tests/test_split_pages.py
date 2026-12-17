from typing import Any
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.split_pages import SplitPages


class TestSplitPagesResource:
    def test_create_split_page_sends_required_and_optional_fields(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": 1}}
        split_pages = SplitPages(client)

        payload: dict[str, Any] = {
            "name": "Marketplace Split",
            "type": "percentage",
            "currency": "NGN",
            "integration": 1001,
            "domain": "test",
            "active": True,
            "bearer_type": "account",
            "subaccounts": [{"sub_account_id": "ACCT_1", "share": 20}],
            "ignored": "extra",
        }

        result = split_pages.create_split_page(payload, options={"idempotency_key": "idem_sp_1"})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/transaction-service/external/v1/split-page",
            body={
                "name": "Marketplace Split",
                "type": "percentage",
                "currency": "NGN",
                "integration": 1001,
                "domain": "test",
                "active": True,
                "bearer_type": "account",
                "subaccounts": [{"sub_account_id": "ACCT_1", "share": 20}],
            },
            options={"idempotency_key": "idem_sp_1"},
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {
                "name": "Split",
                "type": "flat",
                "currency": "NGN",
                "integration": 1,
                "domain": "live",
            },
            {
                "name": "Split",
                "type": "flat",
                "currency": "NGN",
                "integration": "1",
                "domain": "live",
                "active": True,
            },
        ],
    )
    def test_create_split_page_validates_required_fields(self, bad_payload: dict[str, Any]) -> None:
        client = MagicMock(spec=HttpClient)
        split_pages = SplitPages(client)

        with pytest.raises(ValueError, match="name.*type.*currency.*integration.*domain.*active"):
            split_pages.create_split_page(bad_payload)

        client.request.assert_not_called()

    def test_get_all_split_pages_encodes_required_and_optional_params(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        split_pages = SplitPages(client)

        split_pages.get_all_split_pages(
            {
                "page": 1,
                "limit": 10,
                "sort": "desc",
                "searchString": "market",
                "status": True,
                "splitType": "percentage",
                "category": False,
            }
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/split-page/all?page=1&limit=10&sort=desc&searchString=market&status=true&splitType=percentage&category=false",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize(
        "bad_params",
        [
            {},
            {"page": 1, "limit": 10},
            {"page": 1, "limit": 10, "sort": "   "},
        ],
    )
    def test_get_all_split_pages_requires_page_limit_and_sort(
        self, bad_params: dict[str, Any]
    ) -> None:
        client = MagicMock(spec=HttpClient)
        split_pages = SplitPages(client)

        with pytest.raises(ValueError, match="page.*limit.*sort"):
            split_pages.get_all_split_pages(bad_params)

        client.request.assert_not_called()

    def test_get_and_delete_split_page_by_id_or_dict(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        split_pages = SplitPages(client)

        split_pages.get_split_page_by_id(42)
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/split-page/42",
            body=None,
            options=None,
        )

        split_pages.delete_split_page({"id": "sp_99"})
        client.request.assert_called_with(
            "DELETE",
            "/api/transaction-service/external/v1/split-page/sp_99",
            body=None,
            options=None,
        )

    def test_update_split_page_supports_separate_or_combined_id(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        split_pages = SplitPages(client)

        split_pages.update_split_page(15, {"name": "Renamed Split"})
        client.request.assert_called_with(
            "PUT",
            "/api/transaction-service/external/v1/split-page/15",
            body={"name": "Renamed Split"},
            options=None,
        )

        split_pages.update_split_page({"id": 15, "active": False})
        client.request.assert_called_with(
            "PUT",
            "/api/transaction-service/external/v1/split-page/15",
            body={"id": 15, "active": False},
            options=None,
        )

    def test_subaccount_add_update_and_delete_endpoints(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        split_pages = SplitPages(client)

        split_pages.add_subaccount_to_split_page(
            15, {"share": 30, "sub_account_id": "ACCT_2", "ignored": 1}
        )
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/split-page/15/subaccount/add",
            body={"share": 30, "sub_account_id": "ACCT_2"},
            options=None,
        )

        split_pages.update_subaccount_in_split_page(15, {"share": 40, "sub_account_id": "ACCT_2"})
        client.request.assert_called_with(
            "PUT",
            "/api/transaction-service/external/v1/split-page/15/subaccount/update",
            body={"share": 40, "sub_account_id": "ACCT_2"},
            options=None,
        )

        split_pages.delete_subaccount_from_split_page(15)
        client.request.assert_called_with(
            "DELETE",
            "/api/transaction-service/external/v1/split-page/15/subaccount/delete",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_id", ["", "   ", None, False, {}])
    def test_identifier_methods_reject_invalid_id(self, bad_id: Any) -> None:
        client = MagicMock(spec=HttpClient)
        split_pages = SplitPages(client)

        with pytest.raises(ValueError, match="id"):
            split_pages.get_split_page_by_id(bad_id)

        with pytest.raises(ValueError, match="id"):
            split_pages.delete_split_page(bad_id)

        with pytest.raises(ValueError, match="id"):
            split_pages.delete_subaccount_from_split_page(bad_id)

        client.request.assert_not_called()
