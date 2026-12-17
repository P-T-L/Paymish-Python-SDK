from typing import Any
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.transaction_disputes import TransactionDisputes


class TestTransactionDisputesResource:
    def test_list_disputes_sends_get_request(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        disputes = TransactionDisputes(client)

        result = disputes.list_disputes(options={"idempotency_key": "idem_tx_disp_1"})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/disputes",
            body=None,
            options={"idempotency_key": "idem_tx_disp_1"},
        )

    def test_create_dispute_defaults_to_empty_dict_and_accepts_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": 1}}
        disputes = TransactionDisputes(client)

        disputes.create_dispute()
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/disputes",
            body={},
            options=None,
        )

        payload = {"transactionRef": "TX_100", "reason": "Duplicate charge"}
        disputes.create_dispute(payload)
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/disputes",
            body=payload,
            options=None,
        )

    def test_create_dispute_rejects_non_mapping_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        disputes = TransactionDisputes(client)

        with pytest.raises(ValueError, match="payload"):
            disputes.create_dispute("invalid")  # type: ignore[arg-type]

        client.request.assert_not_called()

    @pytest.mark.parametrize(
        "dispute_id,expected_segment",
        [
            (0, "0"),
            (42, "42"),
            ("dsp_tx_77", "dsp_tx_77"),
            ({"disputeId": 88}, "88"),
            ({"id": "dsp_tx_99"}, "dsp_tx_99"),
        ],
    )
    def test_get_dispute_by_id_accepts_identifier(
        self, dispute_id: Any, expected_segment: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": dispute_id}}
        disputes = TransactionDisputes(client)

        disputes.get_dispute_by_id(dispute_id)

        client.request.assert_called_once_with(
            "GET",
            f"/api/transaction-service/external/v1/disputes/{expected_segment}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_id", ["", "   ", None, False, {}])
    def test_get_dispute_by_id_rejects_invalid_id(self, bad_id: Any) -> None:
        client = MagicMock(spec=HttpClient)
        disputes = TransactionDisputes(client)

        with pytest.raises(ValueError, match="disputeId"):
            disputes.get_dispute_by_id(bad_id)

        client.request.assert_not_called()

    def test_update_dispute_sends_put_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": 42}}
        disputes = TransactionDisputes(client)

        disputes.update_dispute({"disputeId": 42}, {"status": "resolved"})

        client.request.assert_called_once_with(
            "PUT",
            "/api/transaction-service/external/v1/disputes/42",
            body={"status": "resolved"},
            options=None,
        )

    def test_update_dispute_validates_id_and_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        disputes = TransactionDisputes(client)

        with pytest.raises(ValueError, match="disputeId"):
            disputes.update_dispute("", {"status": "resolved"})

        with pytest.raises(ValueError, match="payload"):
            disputes.update_dispute(42, None)  # type: ignore[arg-type]

        client.request.assert_not_called()
