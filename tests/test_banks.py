from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.banks import Banks


class TestBanksResource:
    def test_list_sends_get_request(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {
            "status": "success",
            "data": [{"name": "Access Bank", "code": "044"}],
        }
        banks = Banks(client)
        options = {"headers": {"Authorization": "Bearer tok_123"}}

        result = banks.list(options=options)

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/bank",
            body=None,
            options=options,
        )

    def test_resolve_account_sends_encoded_query_params(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {
            "status": "success",
            "data": {
                "account_number": "0123456789",
                "account_name": "Jane Doe",
                "bank_code": "044",
            },
        }
        banks = Banks(client)

        result = banks.resolve_account(
            {"account_number": "0123456789", "bank_code": "044"},
            options={"custom_timeout": 4.0},
        )

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/bank/resolve?account_number=0123456789&bank_code=044",
            body=None,
            options={"custom_timeout": 4.0},
        )

    @pytest.mark.parametrize(
        "bad_params",
        [
            {},
            {"account_number": "0123456789"},
            {"bank_code": "044"},
            {"account_number": "", "bank_code": "044"},
            {"account_number": "0123456789", "bank_code": ""},
        ],
    )
    def test_resolve_account_requires_account_number_and_bank_code(
        self, bad_params: dict[str, str]
    ) -> None:
        client = MagicMock(spec=HttpClient)
        banks = Banks(client)

        with pytest.raises(ValueError, match="account_number.*bank_code"):
            banks.resolve_account(bad_params)  # type: ignore[arg-type]

        client.request.assert_not_called()
