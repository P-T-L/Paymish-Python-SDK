from unittest.mock import MagicMock

from paymish.client import HttpClient
from paymish.resources.transfers import Transfers


class TestTransfersResource:
    def test_list_transfers_omits_query_when_empty(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        transfers = Transfers(client)

        result = transfers.list_transfers(options={"idempotency_key": "idem_txs_1"})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/get-transfer-list",
            body=None,
            options={"idempotency_key": "idem_txs_1"},
        )

    def test_list_transfers_encodes_filters_and_skips_empty_values(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        transfers = Transfers(client)

        transfers.list_transfers(
            {
                "businessId": 10,
                "page": 1,
                "limit": 20,
                "status": "success",
                "transferReference": "REF_001",
                "ignored": "",
                "skipped": None,
            }
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/get-transfer-list?businessId=10&page=1&limit=20&status=success&transferReference=REF_001",
            body=None,
            options=None,
        )

    def test_list_recipients_omits_query_when_empty(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        transfers = Transfers(client)

        transfers.list_recipients()

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/get-recipient-list",
            body=None,
            options=None,
        )

    def test_list_recipients_encodes_filters(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        transfers = Transfers(client)

        transfers.list_recipients(
            {
                "businessId": "biz_42",
                "page": 2,
                "limit": 15,
                "status": "active",
            },
            options={"idempotency_key": "idem_txs_2"},
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/get-recipient-list?businessId=biz_42&page=2&limit=15&status=active",
            body=None,
            options={"idempotency_key": "idem_txs_2"},
        )
