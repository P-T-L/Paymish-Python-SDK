from typing import Any
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.transactions import Transactions


class TestTransactionsResource:
    @pytest.mark.parametrize(
        "reference,expected_segment",
        [
            ("TX_REF_100", "TX_REF_100"),
            ("  TX/REF/200  ", "TX%2FREF%2F200"),
        ],
    )
    def test_verify_transaction_encodes_reference(
        self, reference: str, expected_segment: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"reference": "TX_REF_100"}}
        txs = Transactions(client)

        result = txs.verify_transaction(reference, options={"idempotency_key": "idem_verify_1"})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "GET",
            f"/api/transaction-service/external/v1/verify/{expected_segment}",
            body=None,
            options={"idempotency_key": "idem_verify_1"},
        )

    @pytest.mark.parametrize("bad_ref", ["", "   ", None, 123, False])
    def test_verify_transaction_rejects_invalid_reference(self, bad_ref: Any) -> None:
        client = MagicMock(spec=HttpClient)
        txs = Transactions(client)

        with pytest.raises(ValueError, match="reference"):
            txs.verify_transaction(bad_ref)

        client.request.assert_not_called()

    def test_get_transaction_statistics_encodes_filters_and_from_alias(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"totalCount": 12}}
        txs = Transactions(client)

        txs.get_transaction_statistics(
            {
                "businessId": 10,
                "from_": "2026-12-01",
                "to": "2026-12-17",
                "status": "successful",
                "ignored": "",
            }
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/listStatistics?businessId=10&from=2026-12-01&to=2026-12-17&status=successful",
            body=None,
            options=None,
        )

    def test_export_transactions_csv_and_list_pay_plus_banks(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        txs = Transactions(client)

        txs.export_transactions_csv()
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/csv-list",
            body=None,
            options=None,
        )

        txs.list_pay_plus_banks({"businessId": 10, "status": "active"})
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/bank-list-payplus?businessId=10&status=active",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize(
        "tx_id,expected_segment",
        [
            (0, "0"),
            (501, "501"),
            ("tx_602", "tx_602"),
        ],
    )
    def test_fetch_transaction_accepts_valid_id(self, tx_id: Any, expected_segment: str) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": tx_id}}
        txs = Transactions(client)

        txs.fetch_transaction(tx_id)

        client.request.assert_called_once_with(
            "GET",
            f"/api/transaction-service/external/v1/fetch/{expected_segment}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_id", ["", "   ", None, False])
    def test_fetch_transaction_rejects_invalid_id(self, bad_id: Any) -> None:
        client = MagicMock(spec=HttpClient)
        txs = Transactions(client)

        with pytest.raises(ValueError, match="id"):
            txs.fetch_transaction(bad_id)

        client.request.assert_not_called()
