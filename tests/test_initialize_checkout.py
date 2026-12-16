from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.initialize_checkout import (
    InitializeCheckout,
    InitializeDvaPayload,
    InitializeTransactionPayload,
)


class TestInitializeCheckoutResource:
    def test_initialize_transaction_sends_post_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {
            "status": "success",
            "data": {"authorization_url": "https://checkout.paymish.example/txn_1"},
        }
        checkout = InitializeCheckout(client)
        payload: InitializeTransactionPayload = {"email": "buyer@example.com", "amount": 5000}

        result = checkout.initialize_transaction(
            payload, options={"idempotency_key": "idem_init_1"}
        )

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/transaction-service/external/v1/transaction-initialize",
            body=payload,
            options={"idempotency_key": "idem_init_1"},
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"email": "buyer@example.com"},
            {"amount": 5000},
            {"email": "", "amount": 5000},
            {"email": "buyer@example.com", "amount": None},
            None,
        ],
    )
    def test_initialize_transaction_requires_email_and_amount(self, bad_payload: object) -> None:
        client = MagicMock(spec=HttpClient)
        checkout = InitializeCheckout(client)

        with pytest.raises(ValueError, match="email.*amount.*a transaction"):
            checkout.initialize_transaction(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_initialize_dva_sends_post_payload_with_optional_reference(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {
            "status": "success",
            "data": {"account_number": "1234567890", "reference": "REF_DVA_1"},
        }
        checkout = InitializeCheckout(client)
        payload: InitializeDvaPayload = {
            "email": "buyer@example.com",
            "amount": "25000",
            "reference": "REF_DVA_1",
        }

        result = checkout.initialize_dva(payload, options={"custom_timeout": 6.0})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/transaction-service/external/v1/transaction-initialize/dva",
            body=payload,
            options={"custom_timeout": 6.0},
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"email": "buyer@example.com"},
            {"amount": 1000},
            {"email": "", "amount": 1000},
            {"email": "buyer@example.com", "amount": None},
            None,
        ],
    )
    def test_initialize_dva_requires_email_and_amount(self, bad_payload: object) -> None:
        client = MagicMock(spec=HttpClient)
        checkout = InitializeCheckout(client)

        with pytest.raises(ValueError, match="email.*amount.*a DVA transaction"):
            checkout.initialize_dva(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()
