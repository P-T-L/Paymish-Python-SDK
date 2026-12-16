from io import BytesIO
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.dispute import CreateDisputePayload, Dispute, UpdateDisputePayload


class TestDisputeResource:
    def test_create_dispute_without_image_sends_form_fields(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": "dsp_1"}}
        dispute = Dispute(client)
        payload: CreateDisputePayload = {
            "transactionRef": "TXN_100",
            "disputeReason": "duplicate_charge",
            "disputeDescription": "Charged twice for one order",
        }

        result = dispute.create_dispute(payload, options={"idempotency_key": "idem_dsp_1"})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/dispute-service/external/v1/create-dispute",
            body=payload,
            options={"idempotency_key": "idem_dsp_1"},
        )

    def test_create_dispute_with_image_sends_multipart_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": "dsp_2"}}
        dispute = Dispute(client)
        evidence = BytesIO(b"fake-receipt-bytes")

        dispute.create_dispute(
            {
                "transactionRef": "TXN_101",
                "disputeReason": "service_not_rendered",
                "disputeDescription": "Order never delivered",
                "image": evidence,
            }
        )

        client.request.assert_called_once_with(
            "POST",
            "/api/dispute-service/external/v1/create-dispute",
            body={
                "data": {
                    "transactionRef": "TXN_101",
                    "disputeReason": "service_not_rendered",
                    "disputeDescription": "Order never delivered",
                },
                "files": {"image": evidence},
            },
            options=None,
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"transactionRef": "TXN_100", "disputeReason": "reason"},
            {"transactionRef": "", "disputeReason": "reason", "disputeDescription": "desc"},
            None,
        ],
    )
    def test_create_dispute_requires_mandatory_fields(self, bad_payload: object) -> None:
        client = MagicMock(spec=HttpClient)
        dispute = Dispute(client)

        with pytest.raises(ValueError, match="transactionRef.*disputeReason.*disputeDescription"):
            dispute.create_dispute(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_list_disputes_applies_defaults_and_optional_search(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        dispute = Dispute(client)

        dispute.list_disputes({"page": 2, "limit": 25, "search": "TXN_9"})

        client.request.assert_called_once_with(
            "GET",
            "/api/dispute-service/external/v1/list?limit=25&page=2&search=TXN_9",
            body=None,
            options=None,
        )

    def test_list_disputes_uses_default_pagination_when_omitted(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        dispute = Dispute(client)

        dispute.list_disputes({"search": None})

        client.request.assert_called_once_with(
            "GET",
            "/api/dispute-service/external/v1/list?limit=10&page=1",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize(
        "identifier,expected_ref",
        [
            ("TXN_500", "TXN_500"),
            ({"transactionRef": "TXN_501"}, "TXN_501"),
            ({"reference": "TXN_502"}, "TXN_502"),
        ],
    )
    def test_get_dispute_details_accepts_valid_references(
        self, identifier: object, expected_ref: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {
            "status": "success",
            "data": {"transactionRef": expected_ref},
        }
        dispute = Dispute(client)

        dispute.get_dispute_details(identifier)  # type: ignore[arg-type]

        client.request.assert_called_once_with(
            "GET",
            f"/api/dispute-service/external/v1/dispute-details?transactionRef={expected_ref}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_ref", ["", "   ", None, 123, True, {}])
    def test_get_dispute_details_rejects_invalid_references(self, bad_ref: object) -> None:
        client = MagicMock(spec=HttpClient)
        dispute = Dispute(client)

        with pytest.raises(ValueError, match="transactionRef"):
            dispute.get_dispute_details(bad_ref)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_update_dispute_sends_put_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        dispute = Dispute(client)
        payload: UpdateDisputePayload = {
            "tnxRef": "TXN_700",
            "reason": "Resolved with customer",
            "status": "resolved",
        }

        dispute.update_dispute(payload)

        client.request.assert_called_once_with(
            "PUT",
            "/api/dispute-service/external/v1/update-dispute",
            body=payload,
            options=None,
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"tnxRef": "TXN_700", "reason": "Resolved"},
            {"tnxRef": "TXN_700", "reason": "Resolved", "status": ""},
        ],
    )
    def test_update_dispute_requires_mandatory_fields(self, bad_payload: dict[str, str]) -> None:
        client = MagicMock(spec=HttpClient)
        dispute = Dispute(client)

        with pytest.raises(ValueError, match="tnxRef.*reason.*status"):
            dispute.update_dispute(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()
