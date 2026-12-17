from typing import Any
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.transaction import Transaction


class TestTransactionResource:
    def test_get_documents_encodes_required_and_optional_params(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        tx = Transaction(client)

        tx.get_documents(
            {"businessId": 10, "limit": 20, "page": 1, "channel": "card", "search": ""},
            options={"idempotency_key": "idem_tx_1"},
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/list?businessId=10&limit=20&page=1&channel=card",
            body=None,
            options={"idempotency_key": "idem_tx_1"},
        )

    def test_get_documents_validates_required_params(self) -> None:
        client = MagicMock(spec=HttpClient)
        tx = Transaction(client)

        with pytest.raises(ValueError, match="businessId.*limit.*page"):
            tx.get_documents({"businessId": 10, "limit": 20})

        client.request.assert_not_called()

    def test_transaction_with_card_sends_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"reference": "TX_CARD_1"}}
        tx = Transaction(client)
        payload = {
            "businessId": 10,
            "customerId": "CUS_1",
            "planId": 5,
            "channel": "card",
            "amount": 5000,
            "cardNumber": "4242424242424242",
            "expiryYear": "2029",
            "expiryMonth": "12",
            "cvv": "123",
        }

        tx.transaction_with_card(payload)

        client.request.assert_called_once_with(
            "POST",
            "/api/transaction-service/external/v1/transaction-with-card",
            body=payload,
            options=None,
        )

    def test_transaction_with_ndd_and_qr_send_payloads(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        tx = Transaction(client)

        ndd_payload = {
            "businessId": 10,
            "customerId": "CUS_1",
            "planId": 5,
            "channel": "ndd",
            "amount": 15000,
            "ndd": {"mandateReference": "MND_1"},
        }
        tx.transaction_with_ndd(ndd_payload)
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/transaction-with-ndd",
            body=ndd_payload,
            options=None,
        )

        qr_payload = {
            "businessId": 10,
            "customerId": "CUS_1",
            "planId": 5,
            "channel": "qr",
            "amount": 2500,
            "mch_no": "MCH_01",
            "sub_mch_no": "SUB_01",
        }
        tx.transaction_with_qr(qr_payload)
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/transaction-with-qr",
            body=qr_payload,
            options=None,
        )

    def test_bank_and_ussd_transaction_and_verification_endpoints(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        tx = Transaction(client)

        tx.get_bank_list({"isLive": True})
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/bank-list?isLive=true",
            body=None,
            options=None,
        )

        bank_payload = {
            "businessId": 10,
            "customerId": "CUS_1",
            "channel": "bank",
            "amount": 10000,
            "AccountNumber": "0123456789",
            "DestinationInstitutionCode": "058",
        }
        tx.transaction_with_bank(bank_payload)
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/transaction-with-bank",
            body=bank_payload,
            options=None,
        )

        verify_bank_payload = {
            "DestinationInstitutionCode": "058",
            "AccountNumber": "0123456789",
        }
        tx.verify_bank_details(verify_bank_payload)
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/bank-verify",
            body=verify_bank_payload,
            options=None,
        )

        ussd_payload = {
            "businessId": 10,
            "customerId": "CUS_1",
            "channel": "ussd",
            "amount": 3000,
        }
        tx.transaction_with_ussd(ussd_payload)
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/transaction-with-ussd",
            body=ussd_payload,
            options=None,
        )

        verify_ussd_payload = {"ussdTransactionId": "USSD_777"}
        tx.verify_ussd_transaction(verify_ussd_payload)
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/transaction-with-ussd-verify",
            body=verify_ussd_payload,
            options=None,
        )

    def test_refund_account_debit_and_scheduled_endpoints(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        tx = Transaction(client)

        tx.refund_transaction({"transactionRef": "TX_900", "amount": 2000})
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/refund-transaction",
            body={"transactionRef": "TX_900", "amount": 2000},
            options=None,
        )

        tx.get_refund_list({"businessId": 10, "limit": 10, "page": 1, "from_": "2026-12-01"})
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/refund-list?businessId=10&limit=10&page=1&from=2026-12-01",
            body=None,
            options=None,
        )

        tx.get_refund_details({"businessId": 10, "refundId": "RF_1"})
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/refund-details?businessId=10&refundId=RF_1",
            body=None,
            options=None,
        )

        tx.get_refund_by_reference({"businessId": 10, "reference": "TX_900"})
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/refund-by-reference?businessId=10&reference=TX_900",
            body=None,
            options=None,
        )

        tx.verify_account({"bankCode": "058", "accountNumber": "0123456789"})
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/verify-account",
            body={"bankCode": "058", "accountNumber": "0123456789"},
            options=None,
        )

        tx.get_debit_accounts({"isLive": False})
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/debit-accounts?isLive=false",
            body=None,
            options=None,
        )

        tx.get_scheduled_transactions({"scheduleId": "SCH_55"})
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/scheduled-transactions?scheduleId=SCH_55",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize(
        "fn_call",
        [
            lambda t: t.get_refund_details({"businessId": 10}),
            lambda t: t.get_refund_by_reference({"businessId": 10}),
            lambda t: t.verify_account({"bankCode": "058"}),
            lambda t: t.get_scheduled_transactions({}),
        ],
    )
    def test_validation_rejects_missing_required_fields(self, fn_call: Any) -> None:
        client = MagicMock(spec=HttpClient)
        tx = Transaction(client)

        with pytest.raises(ValueError):
            fn_call(tx)

        client.request.assert_not_called()
