from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.invoices import CreateInvoicePayload, Invoices


class TestInvoicesResource:
    def test_create_invoice_sends_post_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": "inv_1"}}
        invoices = Invoices(client)
        payload: CreateInvoicePayload = {
            "customerEmail": "billing@example.com",
            "amount": 15000,
            "note": "Monthly retainer",
            "sendImmediately": True,
        }

        result = invoices.create_invoice(payload, options={"idempotency_key": "idem_inv_1"})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/payment-service/external/v1/invoices",
            body=payload,
            options={"idempotency_key": "idem_inv_1"},
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"customerEmail": "billing@example.com"},
            {"amount": 15000},
            {"customerEmail": "", "amount": 15000},
            {"customerEmail": "billing@example.com", "amount": None},
            {"customerEmail": "billing@example.com", "amount": True},
            None,
        ],
    )
    def test_create_invoice_requires_customer_email_and_amount(self, bad_payload: object) -> None:
        client = MagicMock(spec=HttpClient)
        invoices = Invoices(client)

        with pytest.raises(ValueError, match="customerEmail.*amount"):
            invoices.create_invoice(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_list_invoices_without_params_omits_query_string(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        invoices = Invoices(client)

        invoices.list_invoices()

        client.request.assert_called_once_with(
            "GET",
            "/api/payment-service/external/v1/invoices",
            body=None,
            options=None,
        )

    def test_list_invoices_filters_none_and_encodes_filters(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        invoices = Invoices(client)

        invoices.list_invoices(
            {
                "status": "paid",
                "startDate": "2026-01-01",
                "endDate": None,
                "search": "retainer",
                "page": 2,
                "limit": 20,
            }
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/payment-service/external/v1/invoices?status=paid&startDate=2026-01-01&search=retainer&page=2&limit=20",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize(
        "identifier,expected_segment",
        [
            (101, "101"),
            ("INV_202", "INV_202"),
            ({"invoiceId": 303}, "303"),
            ({"id": "INV_404"}, "INV_404"),
        ],
    )
    def test_get_invoice_by_id_accepts_valid_identifiers(
        self, identifier: object, expected_segment: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": expected_segment}}
        invoices = Invoices(client)

        invoices.get_invoice_by_id(identifier)  # type: ignore[arg-type]

        client.request.assert_called_once_with(
            "GET",
            f"/api/payment-service/external/v1/invoices/{expected_segment}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_id", [None, "", "   ", False, {}])
    def test_get_invoice_by_id_rejects_missing_identifier(self, bad_id: object) -> None:
        client = MagicMock(spec=HttpClient)
        invoices = Invoices(client)

        with pytest.raises(ValueError, match="invoiceId"):
            invoices.get_invoice_by_id(bad_id)  # type: ignore[arg-type]

        client.request.assert_not_called()
