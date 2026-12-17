from typing import Any
from unittest.mock import MagicMock

import pytest

import paymish
from paymish import (
    Auth,
    Banks,
    Business,
    Customer,
    DedicatedVirtualAccount,
    Dispute,
    HttpClient,
    InitializeCheckout,
    Invoices,
    PaymentPages,
    Paymish,
    Plans,
    Products,
    Recipients,
    Settlements,
    SplitPages,
    Subaccounts,
    Subscription,
    Transaction,
    TransactionCustomer,
    TransactionDisputes,
    Transactions,
    Transfer,
    Transfers,
    Utility,
    VirtualAccounts,
)

EXPECTED_RESOURCES: dict[str, type[Any]] = {
    "auth": Auth,
    "banks": Banks,
    "business": Business,
    "customer": Customer,
    "transaction_customer": TransactionCustomer,
    "dedicated_virtual_account": DedicatedVirtualAccount,
    "dispute": Dispute,
    "transaction_disputes": TransactionDisputes,
    "initialize_checkout": InitializeCheckout,
    "invoices": Invoices,
    "payment_pages": PaymentPages,
    "plans": Plans,
    "products": Products,
    "recipients": Recipients,
    "settlements": Settlements,
    "split_pages": SplitPages,
    "subaccounts": Subaccounts,
    "subscription": Subscription,
    "transaction": Transaction,
    "transactions": Transactions,
    "transfer": Transfer,
    "transfers": Transfers,
    "utility": Utility,
    "virtual_accounts": VirtualAccounts,
}


class TestPaymishFacade:
    def test_top_level_exports_and_all(self) -> None:
        expected_all = {
            "HttpClient",
            "Paymish",
            "PaymishError",
            *[cls.__name__ for cls in EXPECTED_RESOURCES.values()],
        }

        assert hasattr(paymish, "__all__")
        assert set(paymish.__all__) == expected_all
        for symbol in expected_all:
            assert hasattr(paymish, symbol)

    def test_default_initialization_configures_http_client_and_resources(self) -> None:
        sdk = Paymish()

        assert isinstance(sdk.client, HttpClient)
        assert sdk.client.base_url == "https://api.paymish.com"
        assert sdk.client.timeout == 10.0
        assert sdk.client.max_retries == 3
        assert sdk.client.retry_delay_ms == 500

        for attr_name, expected_cls in EXPECTED_RESOURCES.items():
            resource = getattr(sdk, attr_name)
            assert isinstance(resource, expected_cls)
            assert resource._client is sdk.client

    def test_keyword_arguments_override_defaults(self) -> None:
        sdk = Paymish(
            base_url="https://staging.paymish.com/",
            timeout=25.5,
            max_retries=5,
            retry_delay_ms=1000,
        )

        assert sdk.client.base_url == "https://staging.paymish.com"
        assert sdk.client.timeout == 25.5
        assert sdk.client.max_retries == 5
        assert sdk.client.retry_delay_ms == 1000

    def test_dict_options_support_snake_and_camel_case(self) -> None:
        snake_sdk = Paymish(
            {
                "base_url": "https://api.sandbox.paymish.com",
                "timeout": 15,
                "max_retries": 2,
                "retry_delay_ms": 250,
            }
        )
        assert snake_sdk.client.base_url == "https://api.sandbox.paymish.com"
        assert snake_sdk.client.timeout == 15.0
        assert snake_sdk.client.max_retries == 2
        assert snake_sdk.client.retry_delay_ms == 250

        camel_sdk = Paymish(
            {
                "baseUrl": "https://camel.paymish.com",
                "timeout": 8,
                "maxRetries": 1,
                "retryDelayMs": 100,
            }
        )
        assert camel_sdk.client.base_url == "https://camel.paymish.com"
        assert camel_sdk.client.timeout == 8.0
        assert camel_sdk.client.max_retries == 1
        assert camel_sdk.client.retry_delay_ms == 100

    def test_keyword_arguments_take_precedence_over_dict_options(self) -> None:
        sdk = Paymish(
            {
                "base_url": "https://from-dict.paymish.com",
                "timeout": 30.0,
                "max_retries": 4,
                "retry_delay_ms": 750,
            },
            base_url="https://from-kwarg.paymish.com",
            timeout=5.0,
        )

        assert sdk.client.base_url == "https://from-kwarg.paymish.com"
        assert sdk.client.timeout == 5.0
        assert sdk.client.max_retries == 4
        assert sdk.client.retry_delay_ms == 750

    def test_custom_http_client_is_shared_across_all_resources(self) -> None:
        custom_client = MagicMock(spec=HttpClient)
        sdk = Paymish(client=custom_client)

        assert sdk.client is custom_client
        for attr_name in EXPECTED_RESOURCES:
            assert getattr(sdk, attr_name)._client is custom_client

    def test_invalid_base_url_raises_value_error(self) -> None:
        with pytest.raises(ValueError, match="base_url"):
            Paymish(base_url="not-a-valid-url")
