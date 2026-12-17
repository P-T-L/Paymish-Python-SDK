from typing import Any
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.transfer import Transfer


class TestTransferResource:
    def test_get_all_banks_with_and_without_params(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        transfer = Transfer(client)

        transfer.get_all_banks()
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/transfer/all-banks",
            body=None,
            options=None,
        )

        transfer.get_all_banks({"isLive": True, "ignored": ""})
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/transfer/all-banks?isLive=true",
            body=None,
            options=None,
        )

    def test_create_single_transfer_sends_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"transferCode": "TRF_1"}}
        transfer = Transfer(client)
        payload = {
            "amount": 15000,
            "bankCode": "058",
            "accountNumber": "0123456789",
            "accountName": "Ada Lovelace",
            "emailAddress": "ada@example.com",
            "transferReference": "REF_TRF_001",
            "transferNote": "Invoice settlement",
        }

        result = transfer.create_single_transfer(payload, options={"idempotency_key": "idem_trf_1"})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/transaction-service/external/v1/transfer/create-single-transfer",
            body=payload,
            options={"idempotency_key": "idem_trf_1"},
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"amount": 15000, "bankCode": "058", "accountNumber": "0123456789"},
            {
                "amount": True,
                "bankCode": "058",
                "accountNumber": "0123456789",
                "accountName": "Ada Lovelace",
                "emailAddress": "ada@example.com",
                "transferReference": "REF_TRF_001",
            },
        ],
    )
    def test_create_single_transfer_validates_required_fields(
        self, bad_payload: dict[str, Any]
    ) -> None:
        client = MagicMock(spec=HttpClient)
        transfer = Transfer(client)

        with pytest.raises(ValueError, match="amount.*transferReference"):
            transfer.create_single_transfer(bad_payload)

        client.request.assert_not_called()

    def test_get_transfer_list_encodes_required_and_optional_params(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        transfer = Transfer(client)

        transfer.get_transfer_list(
            {
                "businessId": 10,
                "limit": 25,
                "page": 1,
                "transferReference": "REF_TRF_001",
                "status": "success",
            }
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/transfer/get-transfer-list?businessId=10&limit=25&page=1&transferReference=REF_TRF_001&status=success",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize(
        "bad_params",
        [
            {},
            {"businessId": 10, "limit": 25},
            {"businessId": False, "limit": 25, "page": 1},
            {"businessId": 10, "limit": True, "page": 1},
        ],
    )
    def test_get_transfer_list_validates_required_params(self, bad_params: dict[str, Any]) -> None:
        client = MagicMock(spec=HttpClient)
        transfer = Transfer(client)

        with pytest.raises(ValueError, match="businessId.*limit.*page"):
            transfer.get_transfer_list(bad_params)

        client.request.assert_not_called()

    def test_get_balance_and_get_transfer_details(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        transfer = Transfer(client)

        transfer.get_balance({"businessId": 10})
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/transfer/balance?businessId=10",
            body=None,
            options=None,
        )

        transfer.get_transfer_details({"transferCode": "TRF_CODE_1"})
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/transfer/transfer-details?transferCode=TRF_CODE_1",
            body=None,
            options=None,
        )

        with pytest.raises(ValueError, match="businessId"):
            transfer.get_balance({})

        with pytest.raises(ValueError, match="transferCode"):
            transfer.get_transfer_details({})

    def test_submit_bulk_transfer_sends_payload_and_validates_data_list(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        transfer = Transfer(client)
        payload = {
            "debitBankCode": "058",
            "debitAccountNumber": "0987654321",
            "data": [
                {
                    "amount": 2000,
                    "bankCode": "044",
                    "accountNumber": "1122334455",
                }
            ],
        }

        transfer.submit_bulk_transfer(payload)
        client.request.assert_called_once_with(
            "POST",
            "/api/transaction-service/external/v1/transfer/submit-bulk-transfer",
            body=payload,
            options=None,
        )

        with pytest.raises(ValueError, match="debitBankCode.*debitAccountNumber.*data"):
            transfer.submit_bulk_transfer(
                {
                    "debitBankCode": "058",
                    "debitAccountNumber": "0987654321",
                    "data": "not-a-list",
                }
            )
