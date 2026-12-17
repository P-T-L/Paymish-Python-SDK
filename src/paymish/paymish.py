from collections.abc import Mapping
from typing import Any

from .client import HttpClient
from .resources import (
    Auth,
    Banks,
    Business,
    Customer,
    DedicatedVirtualAccount,
    Dispute,
    InitializeCheckout,
    Invoices,
    PaymentPages,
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


class Paymish:
    """Main client facade initializing HttpClient and exposing all Paymish resources."""

    def __init__(
        self,
        options: Mapping[str, Any] | None = None,
        *,
        base_url: str | None = None,
        timeout: float | None = None,
        max_retries: int | None = None,
        retry_delay_ms: int | None = None,
        client: HttpClient | None = None,
    ) -> None:
        opts: dict[str, Any] = dict(options) if isinstance(options, Mapping) else {}

        resolved_base_url: str = (
            base_url
            if base_url is not None
            else opts.get("base_url", opts.get("baseUrl", "https://api.paymish.com"))
        )
        resolved_timeout: float = timeout if timeout is not None else opts.get("timeout", 10.0)
        resolved_max_retries: int = (
            max_retries
            if max_retries is not None
            else opts.get("max_retries", opts.get("maxRetries", 3))
        )
        resolved_retry_delay_ms: int = (
            retry_delay_ms
            if retry_delay_ms is not None
            else opts.get("retry_delay_ms", opts.get("retryDelayMs", 500))
        )

        self.client: HttpClient = client or HttpClient(
            base_url=resolved_base_url,
            timeout=float(resolved_timeout),
            max_retries=int(resolved_max_retries),
            retry_delay_ms=int(resolved_retry_delay_ms),
        )

        self.auth = Auth(self.client)
        self.business = Business(self.client)
        self.customer = Customer(self.client)
        self.transaction_customer = TransactionCustomer(self.client)
        self.dedicated_virtual_account = DedicatedVirtualAccount(self.client)
        self.banks = Banks(self.client)
        self.dispute = Dispute(self.client)
        self.transaction_disputes = TransactionDisputes(self.client)
        self.initialize_checkout = InitializeCheckout(self.client)
        self.invoices = Invoices(self.client)
        self.payment_pages = PaymentPages(self.client)
        self.plans = Plans(self.client)
        self.products = Products(self.client)
        self.recipients = Recipients(self.client)
        self.settlements = Settlements(self.client)
        self.split_pages = SplitPages(self.client)
        self.subaccounts = Subaccounts(self.client)
        self.subscription = Subscription(self.client)
        self.transaction = Transaction(self.client)
        self.transactions = Transactions(self.client)
        self.transfer = Transfer(self.client)
        self.transfers = Transfers(self.client)
        self.utility = Utility(self.client)
        self.virtual_accounts = VirtualAccounts(self.client)
