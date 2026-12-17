from typing import Any
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.settlements import Settlements


class TestSettlementsResource:
    def test_list_settlements_omits_query_when_empty(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        settlements = Settlements(client)

        settlements.list_settlements()

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/settlements",
            body=None,
            options=None,
        )

    def test_list_settlements_encodes_filters_and_from_alias(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        settlements = Settlements(client)

        settlements.list_settlements(
            {
                "page": 1,
                "limit": 25,
                "status": "settled",
                "from_": "2026-12-01",
                "to": "2026-12-16",
            },
            options={"idempotency_key": "idem_stl_1"},
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/settlements?page=1&limit=25&status=settled&from=2026-12-01&to=2026-12-16",
            body=None,
            options={"idempotency_key": "idem_stl_1"},
        )

    def test_list_settlements_accepts_literal_from_key_in_dict(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        settlements = Settlements(client)

        params: dict[str, Any] = {"from": "2026-11-01", "status": ""}
        settlements.list_settlements(params)

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/settlements?from=2026-11-01",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize(
        "reference,expected_segment",
        [
            ("STL_REF_100", "STL_REF_100"),
            ({"reference": "STL_REF_200"}, "STL_REF_200"),
            ("STL/REF/300", "STL%2FREF%2F300"),
        ],
    )
    def test_list_settlement_transactions_encodes_reference_and_params(
        self, reference: Any, expected_segment: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        settlements = Settlements(client)

        settlements.list_settlement_transactions(reference, {"page": 2, "limit": 50})

        client.request.assert_called_once_with(
            "GET",
            f"/api/transaction-service/external/v1/settlements/{expected_segment}/transactions?page=2&limit=50",
            body=None,
            options=None,
        )

    def test_list_settlement_transactions_without_params_omits_query(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        settlements = Settlements(client)

        settlements.list_settlement_transactions("STL_REF_400")

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/settlements/STL_REF_400/transactions",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_ref", ["", "   ", None, 123, False, {}])
    def test_list_settlement_transactions_rejects_missing_reference(self, bad_ref: Any) -> None:
        client = MagicMock(spec=HttpClient)
        settlements = Settlements(client)

        with pytest.raises(ValueError, match="reference"):
            settlements.list_settlement_transactions(bad_ref)

        client.request.assert_not_called()
