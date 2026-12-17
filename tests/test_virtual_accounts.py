from typing import Any
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.virtual_accounts import VirtualAccounts


class TestVirtualAccountsResource:
    def test_list_virtual_accounts_with_and_without_params(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        accounts = VirtualAccounts(client)

        accounts.list_virtual_accounts()
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/virtual-accounts",
            body=None,
            options=None,
        )

        accounts.list_virtual_accounts({"page": 1, "limit": 20, "ignored": ""})
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/virtual-accounts?page=1&limit=20",
            body=None,
            options=None,
        )

    def test_create_virtual_account_defaults_and_accepts_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": 1}}
        accounts = VirtualAccounts(client)

        accounts.create_virtual_account()
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/virtual-accounts",
            body={},
            options=None,
        )

        payload = {
            "customerId": "CUS_500",
            "accountName": "Ada Lovelace",
            "currency": "NGN",
            "bankCode": "058",
            "isLive": True,
        }
        accounts.create_virtual_account(payload, options={"idempotency_key": "idem_va_1"})
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/virtual-accounts",
            body=payload,
            options={"idempotency_key": "idem_va_1"},
        )

    def test_create_virtual_account_rejects_non_mapping_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        accounts = VirtualAccounts(client)

        with pytest.raises(ValueError, match="payload"):
            accounts.create_virtual_account("invalid")  # type: ignore[arg-type]

        client.request.assert_not_called()

    @pytest.mark.parametrize(
        "account_id,expected_segment",
        [
            (0, "0"),
            (77, "77"),
            ("va_88", "va_88"),
            ("va/99", "va%2F99"),
        ],
    )
    def test_get_virtual_account_accepts_valid_id(
        self, account_id: Any, expected_segment: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": account_id}}
        accounts = VirtualAccounts(client)

        accounts.get_virtual_account(account_id)

        client.request.assert_called_once_with(
            "GET",
            f"/api/transaction-service/external/v1/virtual-accounts/{expected_segment}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_id", ["", "   ", None, False])
    def test_get_and_update_virtual_account_reject_invalid_id(self, bad_id: Any) -> None:
        client = MagicMock(spec=HttpClient)
        accounts = VirtualAccounts(client)

        with pytest.raises(ValueError, match="id"):
            accounts.get_virtual_account(bad_id)

        with pytest.raises(ValueError, match="id"):
            accounts.update_virtual_account(bad_id, {"active": False})

        client.request.assert_not_called()

    def test_update_virtual_account_sends_put_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": 77, "active": False}}
        accounts = VirtualAccounts(client)

        accounts.update_virtual_account(77, {"accountName": "Ada Updated", "active": False})

        client.request.assert_called_once_with(
            "PUT",
            "/api/transaction-service/external/v1/virtual-accounts/77",
            body={"accountName": "Ada Updated", "active": False},
            options=None,
        )
