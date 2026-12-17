# Paymish Python SDK

The Python SDK for integrating with the **Paymish API**, built around `requests`, type annotations, a `src/` package layout, and `setuptools`.

**Official Developer API docs:** https://docs.paymish.com/

**Official Swagger API docs:** https://api.paymish.com/api/user-service/external/v1/docs/

---

## Features

- **Resilient HTTP Engine:** Automatic retries with exponential backoff (`retry_delay_ms * 2^(attempt - 1)`) for transient `5xx` responses and request timeouts.
- **Automatic Idempotency:** Generates `Idempotency-Key` headers (`sdk_auto_<uuid>`) for state-changing requests (`POST`, `PUT`, `PATCH`) unless an explicit key is provided.
- **Flexible Request Payloads:** Supports JSON bodies, raw `str`/`bytes` bodies, and multipart `data` + `files` uploads (omitting the default `application/json` `Content-Type` for multipart requests).
- **Data Sanitization:** Redacts sensitive fields (such as API keys, tokens, passwords, and authorization headers) and matching token/secret strings on `PaymishError.request_data`.
- **Developer Tooling:** Configured for `pytest` unit testing and `ruff` linting/formatting.

---

## Installation

> **Requirement:** Python `>= 3.11` is targeted in `pyproject.toml`, with `requests` as the runtime HTTP dependency.

### From Package / Registry

```bash
pip install paymish-sdk
```

### From Source (Local Development)

Clone the repository and install in editable mode from the project root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

---

## Quick Start

### Using the `Paymish` Client

```python
from paymish import Paymish, PaymishError

sdk = Paymish(
    base_url="[https://api.paymish.com](https://api.paymish.com)",  # Optional (default: "[https://api.paymish.com](https://api.paymish.com)")
    timeout=10.0,  # Optional request timeout in seconds (default: 10.0)
    max_retries=3,  # Optional max retries on 5xx and timeouts (default: 3)
    retry_delay_ms=500,  # Optional initial backoff delay in ms (default: 500)
)

try:
    token_response = sdk.auth.generate_token(
        {
            "public_key": "pk_test_123456789",
            "secret_key": "sk_test_987654321",
        }
    )
    print("Token response:", token_response)
except PaymishError as exc:
    print(f"PaymishError [{exc.status_code}]: {exc.message}")
    print("Errors:", exc.errors)
    print("Sanitized Request Data:", exc.request_data)
```

### Using `HttpClient` Directly

```python
from paymish.client import HttpClient
from paymish.exceptions import PaymishError

client = HttpClient(
    base_url="[https://api.paymish.com](https://api.paymish.com)",
    timeout=10.0,
    max_retries=3,
    retry_delay_ms=500,
)

try:
    response = client.request(
        "POST",
        "/api/user-service/external/v1/generate-token",
        body={
            "public_key": "pk_test_123456789",
            "secret_key": "sk_test_987654321",
        },
    )
    print("Response:", response)
except PaymishError as exc:
    print(f"PaymishError [{exc.status_code}]: {exc.message}")
    print("Errors:", exc.errors)
    print("Sanitized Request Data:", exc.request_data)
```

---

## Client Configuration

Pass keyword arguments to `HttpClient` to customize base URL validation, timeouts, and retry behavior:

```python
from paymish.client import HttpClient

client = HttpClient(
    base_url="[https://api.paymish.com](https://api.paymish.com)",
    timeout=10.0,
    max_retries=3,
    retry_delay_ms=500,
)
```

### Constructor Options

| Parameter        | Type    | Default                     | Description                                                                                         |
| :--------------- | :------ | :-------------------------- | :-------------------------------------------------------------------------------------------------- |
| `base_url`       | `str`   | `"https://api.paymish.com"` | Base API endpoint. Enforces `http` or `https` scheme, requires a host, and strips trailing slashes. |
| `timeout`        | `float` | `10.0`                      | Default request timeout in seconds.                                                                 |
| `max_retries`    | `int`   | `3`                         | Maximum retry attempts for retryable `5xx` responses and requests.Timeout errors.                   |
| `retry_delay_ms` | `int`   | `500`                       | Base delay in milliseconds for exponential backoff (`retry_delay_ms * 2 ** (attempt - 1)`).         |

---

## API Reference

### `HttpClient.request(...)`

```python
client.request(
    method: str,
    endpoint: str,
    body: Any = None,
    options: dict[str, Any] | None = None,
    custom_timeout: float | None = None,
) -> dict[str, Any]
```

- `method` **(Required):** HTTP verb (`"GET"`, `"POST"`, `"PUT"`, `"PATCH"`, `"DELETE"`, etc.).
- `endpoint` **(Required):** Path appended to `base_url` (for example, `"/v1/banks"`).
- `body` **(Optional):** Dict serialized as JSON, a `dict` containing `"files"` (and optional `"data"`) for multipart uploads, or `str/bytes` sent as `data`.
- `options` **(Optional):** Either a structured options dict (`headers`, `idempotency_key` / `idempotencyKey`, `custom_timeout` / `customTimeout`) or a flat dict of string headers.
- `custom_timeout` **(Optional):** Per-request timeout override in seconds (takes precedence over `options` timeout and `self.timeout`).

### Auth Resource (`paymish.resources.auth.Auth`)

#### `generate_token(credentials, options=None)`

Generates an authentication token using public and secret keys.

- **Endpoint:** `POST /api/user-service/external/v1/generate-token`
- `credentials: AuthCredentials` **(Required):** Dict containing `public_key` and `secret_key` strings.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Banks Resource (`paymish.resources.banks.Banks`)

#### `list(options=None)`

Retrieves the list of banks supported by Paymish.

- **Endpoint:** `GET /api/transaction-service/external/v1/bank`
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `resolve_account(params, options=None)`

Confirms that an account number exists at a bank and returns the account details.

- **Endpoint:** `GET /api/transaction-service/external/v1/bank/resolve`
- `params: ResolveAccountParams` **(Required):** Dict containing `account_number` and `bank_code` strings.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Business Resource (`paymish.resources.business.Business`)

#### `change_mode(payload, options=None)`

Changes the mode (`True` for live, `False` for test/not live) of the business.

- **Endpoint:** `POST /api/user-service/external/v1/change-business-mode`
- `payload: ChangeBusinessModePayload | bool` **(Required):** A boolean or dict with `{"isLive": bool}`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_details(options=None)`

Retrieves full details for the authenticated business profile.

- **Endpoint:** `GET /api/user-service/external/v1/get-business-detail`
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `create_business(payload, options=None)`

Adds a new business profile.

- **Endpoint:** `POST /api/user-service/external/v1/add-new-business`
- `payload: CreateBusinessPayload` **(Required):** Dict containing `countryId`, `businessName`, `businessCategory`, and optional `businessDescription`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `list_businesses(options=None)`

Retrieves the list of businesses associated with the account.

- **Endpoint:** `GET /api/user-service/external/v1/business-list`
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Customer Resource (`paymish.resources.customer.Customer`)

#### `create_customer(payload, options=None)`

Creates a new customer record.

- **Endpoint:** `POST /api/customer-service/external/v1/create`
- `payload: CreateCustomerPayload` **(Required):** Dict with `email`, `firstName`, `lastName`, `phoneNumber`, `countryId`, and optional `dialingCodeId` or `businessId`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `update_customer(payload, options=None)`

Updates an existing customer record.

- **Endpoint:** `PUT /api/customer-service/external/v1/customer-update`
- `payload: UpdateCustomerPayload` **(Required):** Dict containing `customerReference` and optional profile fields (`firstName`, `lastName`, `phoneNumber`, `dialingCodeId`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `list_customers(params=None, options=None)`

Retrieves a paginated list of customers (defaults to `page=1` and `limit=10`).

- **Endpoint:** `GET /api/customer-service/external/v1/list`
- `params: ListCustomersParams | dict[str, Any] | None` **(Optional):** Query parameters such as `page`, `limit`, and `search`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `blacklist_customer(payload, options=None)`

Blacklists or whitelists a customer.

- **Endpoint:** `PUT /api/customer-service/external/v1/black-listed`
- `payload: BlacklistCustomerPayload` **(Required):** Dict containing `customerReference` (`str`) and `isBlackListed` (`bool`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_customer_by_id(identifier, options=None)`

Retrieves customer details by integer ID (accepts an `int`, numeric `str`, or dict with `customerId`, `id`, or `customerReference`).

- **Endpoint:** `GET /api/customer-service/external/v1/get-customer-by-id`
- `identifier: int | str | CustomerIdentifierObject` **(Required):** Customer ID or identifier dict.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Dedicated Virtual Account Resource (`paymish.resources.dedicated_virtual_account.DedicatedVirtualAccount`)

#### `create_account(payload, options=None)`

Creates a new dedicated virtual account.

- **Endpoint:** `POST /api/transaction-service/external/v1/dedicated-virtual-accounts`
- `payload: dict[str, Any]` **(Required):** Non-empty request payload dict.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `list_accounts(params=None, options=None)`

Retrieves a paginated list of dedicated virtual accounts (defaults to `page=1` and `limit=10`).

- **Endpoint:** `GET /api/transaction-service/external/v1/dedicated-virtual-accounts`
- `params: ListDedicatedAccountsParams | dict[str, Any] | None` **(Optional):** Query parameters such as `page`, `limit`, and `search`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_account_by_customer_id(identifier, options=None)`

Retrieves a dedicated virtual account by customer ID.

- **Endpoint:** `GET /api/transaction-service/external/v1/dedicated-virtual-accounts/{customerId}`
- `identifier: int | str | DedicatedAccountIdentifierObject` **(Required):** Customer ID value or dict containing `customerId` or `id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `update_account_by_customer_id(identifier, payload, options=None)`

Updates a dedicated virtual account by customer ID.

- **Endpoint:** `PUT /api/transaction-service/external/v1/dedicated-virtual-accounts/{customerId}`
- `identifier: int | str | DedicatedAccountIdentifierObject` **(Required):** Customer ID value or dict containing `customerId` or `id`.
- `payload: dict[str, Any]` **(Required):** Non-empty update payload dict.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `requery_account(params, options=None)`

Requeries the status of a dedicated virtual account.

- **Endpoint:** `GET /api/transaction-service/external/v1/dedicated-virtual-accounts/requery`
- `params: RequeryDedicatedAccountParams` **(Required):** Dict with `account_number`, `provider_slug`, and optional `date`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `assign_account(payload, options=None)`

Assigns a dedicated virtual account.

- **Endpoint:** `POST /api/transaction-service/external/v1/dedicated-virtual-accounts/assign`
- `payload: AssignDedicatedAccountPayload` **(Required):** Dict with `first_name`, `last_name`, `email`, and `phone`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Dispute Resource (`paymish.resources.dispute.Dispute`)

#### `create_dispute(payload, options=None)`

Creates a dispute and optionally attaches evidence via `image`.

- **Endpoint:** `POST /api/dispute-service/external/v1/create-dispute`
- `payload: CreateDisputePayload` **(Required):** Dict with `transactionRef`, `disputeReason`, `disputeDescription`, and optional `image` (sent as multipart `data` + `files` when provided).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `list_disputes(params=None, options=None)`

Retrieves a paginated list of disputes (defaults to `limit=10` and `page=1`).

- **Endpoint:** `GET /api/dispute-service/external/v1/list`
- `params: ListDisputesParams | dict[str, Any] | None` **(Optional):** Query parameters such as `limit`, `page`, and `search`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_dispute_details(transaction_ref, options=None)`

Retrieves dispute details by transaction reference.

- **Endpoint:** `GET /api/dispute-service/external/v1/dispute-details`
- `transaction_ref: str | DisputeReferenceObject` **(Required):** Transaction reference string or dict containing `transactionRef` or `reference`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `update_dispute(payload, options=None)`

Updates an existing dispute record.

- **Endpoint:** `PUT /api/dispute-service/external/v1/update-dispute`
- `payload: UpdateDisputePayload` **(Required):** Dict containing `tnxRef`, `reason`, and `status`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Initialize Checkout Resource (`paymish.resources.initialize_checkout.InitializeCheckout`)

#### `initialize_transaction(payload, options=None)`

Initializes a transaction.

- **Endpoint:** `POST /api/transaction-service/external/v1/transaction-initialize`
- `payload: InitializeTransactionPayload` **(Required):** Dict containing `email` (`str`) and `amount` (`str | int | float`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `initialize_dva(payload, options=None)`

Initializes a transaction with a Dynamic Virtual Account (DVA).

- **Endpoint:** `POST /api/transaction-service/external/v1/transaction-initialize/dva`
- `payload: InitializeDvaPayload` **(Required):** Dict containing `email` (`str`), `amount` (`str | int | float`), and optional `reference` (`str`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Invoices Resource (`paymish.resources.invoices.Invoices`)

#### `create_invoice(payload, options=None)`

Creates an invoice.

- **Endpoint:** `POST /api/payment-service/external/v1/invoices`
- `payload: CreateInvoicePayload` **(Required):** Dict with `customerEmail` (`str`), `amount` (`int | float`), and optional `note` (`str`) or `sendImmediately` (`bool`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `list_invoices(params=None, options=None)`

Retrieves a paginated list of invoices with optional filters.

- **Endpoint:** `GET /api/payment-service/external/v1/invoices`
- `params: ListInvoicesParams | dict[str, Any] | None` **(Optional):** Query parameters such as `status`, `startDate`, `endDate`, `search`, `page`, and `limit`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_invoice_by_id(invoice_id, options=None)`

Retrieves a single invoice by its ID.

- **Endpoint:** `GET /api/payment-service/external/v1/invoices/{id}`
- `invoice_id: int | str | InvoiceIdentifierObject` **(Required):** Invoice ID value or dict containing `invoiceId` or `id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Payment Pages Resource (`paymish.resources.payment_pages.PaymentPages`)

#### `check_custom_link_exists(payload, options=None)`

Checks if a custom payment page link exists.

- **Endpoint:** `POST /api/payment-service/external/v1/payment-pages/custom-link-check-exist`
- `payload: CheckCustomLinkExistsPayload` **(Required):** Dict containing `customLink` (`str`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `create_payment_page(payload, options=None)`

Creates a new payment page (supports optional `image` upload).

- **Endpoint:** `POST /api/payment-service/external/v1/payment-pages/create-pages`
- `payload: CreatePaymentPagePayload | dict[str, Any]` **(Required):** Dict with `businessId` (`int`), `pageName` (`str`), and optional `image`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_payment_pages(params=None, options=None)`

Retrieves a paginated list of payment pages with optional filters.

- **Endpoint:** `GET /api/payment-service/external/v1/payment-pages/get-pages`
- `params: GetPaymentPagesParams | dict[str, Any] | None` **(Optional):** Query parameters such as `status`, `searchPageText`, `startDate`, `endDate`, `page`, `limit`, and `sort`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_page_details(params, options=None)`

Retrieves details of a specific payment page by its ID.

- **Endpoint:** `GET /api/payment-service/external/v1/payment-pages/get-page-details`
- `params: PaymentPageId | PaymentPageIdObject` **(Required):** Page ID value or dict containing `pageId` or `id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `update_payment_page(payload, options=None)`

Updates the details of an existing payment page.

- **Endpoint:** `PUT /api/payment-service/external/v1/payment-pages/update-page-details`
- `payload: UpdatePaymentPagePayload | dict[str, Any]` **(Required):** Dict containing `pageId` (or `id`) and optional update fields (`pageName`, `image`, etc.).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `update_page_status(payload, options=None)`

Updates the status of a specific payment page.

- **Endpoint:** `PUT /api/payment-service/external/v1/payment-pages/update-page-status`
- `payload: UpdatePageStatusPayload` **(Required):** Dict containing `pageId` and `status` (`str`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `delete_page(payload, options=None)`

Deletes (or marks as deleted) a payment page.

- **Endpoint:** `POST /api/payment-service/external/v1/payment-pages/delete-page`
- `payload: DeletePagePayload` **(Required):** Dict containing `pageId` and `isDeleted` (`bool`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_associated_products(params, options=None)`

Retrieves products associated with a payment page.

- **Endpoint:** `GET /api/payment-service/external/v1/payment-pages/payment-page-get-product`
- `params: PaymentPageId | GetAssociatedProductsParams` **(Required):** Page ID value or dict with `pageId` (or `id`) and optional `searchProduct`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `add_product_to_payment_page(payload, options=None)`

Adds products to a payment page.

- **Endpoint:** `POST /api/payment-service/external/v1/payment-pages/payment-page-add-product`
- `payload: AddProductToPaymentPagePayload` **(Required):** Dict with `pageId` (or `id`) and `productIds` (`str` or `list[int | str]`, comma-joined when passed as a list).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `delete_product_from_payment_page(payload, options=None)`

Deletes a product from a payment page.

- **Endpoint:** `POST /api/payment-service/external/v1/payment-pages/payment-page-delete-product`
- `payload: PaymentPageId | DeleteProductFromPaymentPageObject` **(Required):** Product-page ID value or dict with `paymentPageProductId` or `id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `initiate_checkout_dynamic_virtual_account(payload, options=None)`

Initiates a dynamic virtual account for a payment page checkout session.

- **Endpoint:** `POST /api/payment-service/external/v1/payment-pages/initiate-initialize-checkout-dynamic-virtual-account`
- `payload: InitiateCheckoutDvaPayload` **(Required):** Dict with `accessCode` (or `access_code`), numeric `amount`, and optional `email`, `pageReference` (or `page_reference`), or `transferSelectedAt`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `list_payment_pages(options=None)`

Retrieves a list of payment pages via the transaction service.

- **Endpoint:** `GET /api/transaction-service/external/v1/payment-pages`
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `create_payment_page_transaction_service(payload=None, options=None)`

Creates a payment page via the transaction service.

- **Endpoint:** `POST /api/transaction-service/external/v1/payment-pages`
- `payload: dict[str, Any] | None` **(Optional):** Request payload dict (defaults to `{}`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Plans Resource (`paymish.resources.plans.Plans`)

#### `create_plan(payload, options=None)`

Creates a new payment plan.

- **Endpoint:** `POST /api/payment-service/external/v1/plans/create-plan`
- `payload: CreatePlanPayload` **(Required):** Dict with `businessId`, `planName`, `planDescription`, `planAmount`, `interval`, `maxNoOfPayment`, and `isSubscriptionPageForThisPlan`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_plans(params=None, options=None)`

Retrieves a paginated list of payment plans with optional filters.

- **Endpoint:** `GET /api/payment-service/external/v1/plans/get-plans`
- `params: GetPlansParams | dict[str, Any] | None` **(Optional):** Filter and pagination query parameters (`status`, `interval`, `noOfSubscriptions`, `amount`, `revenueAmount`, `searchPlanText`, `startDate`, `endDate`, `limit`, `page`, and comparison types).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_plan_details(identifier, options=None)`

Retrieves detailed information for a specific payment plan.

- **Endpoint:** `GET /api/payment-service/external/v1/plans/get-plan-details`
- `identifier: PlanId | PlanIdentifierObject` **(Required):** Plan ID value or dict containing `planId` or `id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `update_plan_details(payload, options=None)`

Updates details for an existing payment plan.

- **Endpoint:** `PUT /api/payment-service/external/v1/plans/update-plan-details`
- `payload: UpdatePlanDetailsPayload` **(Required):** Dict with `planId`, `planName`, `planDescription`, `planAmount`, `interval`, and `maxNoOfPayment`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `delete_plan(payload, options=None)`

Deletes or updates the status of an existing payment plan.

- **Endpoint:** `POST /api/payment-service/external/v1/plans/delete-plan`
- `payload: DeletePlanPayload` **(Required):** Dict with `planId` and `status`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `list_plans_transaction_service(params=None, options=None)`

Retrieves a list of payment plans via the transaction service.

- **Endpoint:** `GET /api/transaction-service/external/v1/plans`
- `params: ListTransactionPlansParams | dict[str, Any] | None` **(Optional):** Query parameters such as `page`, `limit`, and `search`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `create_plan_transaction_service(payload=None, options=None)`

Creates a new payment plan via the transaction service.

- **Endpoint:** `POST /api/transaction-service/external/v1/plans`
- `payload: dict[str, Any] | None` **(Optional):** Request payload dict (defaults to `{}`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Products Resource (`paymish.resources.products.Products`)

#### `create_product(payload, options=None)`

Creates a new product.

- **Endpoint:** `POST /api/payment-service/external/v1/products/create-product`
- `payload: CreateProductPayload | dict[str, Any]` **(Required):** Dict with `businessId`, `productName`, `productDescription`, `productPrice`, `quantityType`, `quantityStock`, and `isPhysical`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_products(params=None, options=None)`

Retrieves a paginated list of products with optional filters.

- **Endpoint:** `GET /api/payment-service/external/v1/products/get-products`
- `params: GetProductsParams | dict[str, Any] | None` **(Optional):** Filter and pagination query parameters (`status`, `quantityType`, `quantityStock`, `quantityStockType`, `productPrice`, `productPriceType`, `searchPlanText`, `startDate`, `endDate`, `limit`, `page`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_product_details(identifier, options=None)`

Retrieves detailed information for a specific product.

- **Endpoint:** `GET /api/payment-service/external/v1/products/get-product-details`
- `identifier: ProductId | ProductIdentifierObject` **(Required):** Product ID value or dict containing `productId` or `id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `delete_product(payload, options=None)` and `archive_product(payload, options=None)`

Deletes or archives/unarchives an existing product.

- **Endpoints:** `POST /api/payment-service/external/v1/products/delete-product` and `POST /api/payment-service/external/v1/products/archive-product`
- `payload: ProductStatusActionPayload | dict[str, Any]` **(Required):** Dict with `productId` and boolean `status`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `update_product_details(payload, options=None)`

Updates detailed information for an existing product.

- **Endpoint:** `PUT /api/payment-service/external/v1/products/update-product-details`
- `payload: UpdateProductDetailsPayload | dict[str, Any]` **(Required):** Dict containing all required product configuration, pricing, inventory, and checkout fields.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `product_upload_media(payload, options=None)` and `add_digital_download_files(payload, options=None)`

Uploads product media or digital download files using multipart `data` and `files`.

- **Endpoints:** `POST /api/payment-service/external/v1/products/product-upload-media` and `POST /api/payment-service/external/v1/products/add-digital-download-files`
- `payload: ProductFileUploadPayload | dict[str, Any]` **(Required):** Dict with `productId` and `media`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_product_media(identifier, options=None)`, `get_product_inventory_details(identifier, options=None)`, `get_digital_download_files(identifier, options=None)`, and `get_delivery_fees(identifier, options=None)`

Retrieves product media, inventory details, digital download files, or delivery fees by product ID.

- **Endpoints:** `GET /api/payment-service/external/v1/products/get-product-media`, `GET /api/payment-service/external/v1/products/get-product-inventory-details`, `GET /api/payment-service/external/v1/products/get-digital-download-files`, and `GET /api/payment-service/external/v1/products/get-delivery-fees`
- `identifier: ProductId | ProductIdentifierObject` **(Required):** Product ID value or dict containing `productId` or `id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `delete_product_media(payload, options=None)`, `rename_digital_download_files(payload, options=None)`, `delete_digital_download_files(payload, options=None)`, and `set_download_link_expiry(payload, options=None)`

Manages product media deletion, digital download file renaming/deletion, and download link expiry settings.

- **Endpoints:** `POST /api/payment-service/external/v1/products/delete-product-media`, `PUT /api/payment-service/external/v1/products/rename-digital-download-files`, `POST /api/payment-service/external/v1/products/delete-digital-download-files`, and `PUT /api/payment-service/external/v1/products/set-download-link-expiry`
- `payload` **(Required):** Dict matching the respective operation payload schema.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `add_delivery_fees(payload, options=None)`, `update_delivery_fees(payload, options=None)`, `delete_delivery_fees(payload, options=None)`, and `slug_exist(payload, options=None)`

Manages delivery fees per location and checks product slug availability.

- **Endpoints:** `POST /api/payment-service/external/v1/products/add-delivery-fees`, `PUT /api/payment-service/external/v1/products/update-delivery-fees`, `POST /api/payment-service/external/v1/products/delete-delivery-fees`, and `POST /api/payment-service/external/v1/products/slugExist`
- `payload` **(Required):** Delivery fee payload dict or slug string/dict.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `add_discount_code(payload, options=None)`, `get_discount_codes(params=None, options=None)`, `update_discount_code_details(payload=None, options=None)`, and `verify_discount_code(payload, options=None)`

Creates, lists, updates, and verifies product discount codes.

- **Endpoints:** `POST /api/payment-service/external/v1/products/add-discount-code`, `GET /api/payment-service/external/v1/products/get-discount-codes`, `PUT /api/payment-service/external/v1/products/update-discount-code-details`, and `POST /api/payment-service/external/v1/products/verify-discount-code`
- `params` / `payload` **(Required/Optional):** Discount code parameters or payload dicts as documented on each method.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Recipients Resource (`paymish.resources.recipients.Recipients`)

#### `get_recipient_list(params, options=None)`

Retrieves a paginated list of transfer recipients for a business.

- **Endpoint:** `GET /api/transaction-service/external/v1/transfer/get-recipient-list`
- `params: GetRecipientListParams | dict[str, Any]` **(Required):** Dict with required `businessId`, `limit`, and `page`, plus optional `status` (`bool`) and `searchRecipientAccountName` (`str`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_recipient_details(identifier, options=None)`

Retrieves details for a specific recipient by recipient code.

- **Endpoint:** `GET /api/transaction-service/external/v1/transfer/get-recipient-details`
- `identifier: str | RecipientCodeObject | Mapping[str, Any]` **(Required):** Recipient code string or dict containing `recipientCode`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `delete_recipient(identifier, options=None)`

Deletes a transfer recipient by recipient ID.

- **Endpoint:** `DELETE /api/transaction-service/external/v1/transfer/recipient`
- `identifier: RecipientId | RecipientIdObject | Mapping[str, Any]` **(Required):** Recipient ID value or dict containing `recipientId`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `blacklist_recipient(payload, options=None)`

Blacklists or unblacklists a transfer recipient.

- **Endpoint:** `POST /api/transaction-service/external/v1/transfer/blacklist-recipient`
- `payload: BlacklistRecipientPayload | dict[str, Any]` **(Required):** Dict with `recipientId` and boolean `isBlackListed`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Settlements Resource (`paymish.resources.settlements.Settlements`)

#### `list_settlements(params=None, options=None)`

Retrieves a list of settlements with optional filtering and pagination.

- **Endpoint:** `GET /api/transaction-service/external/v1/settlements`
- `params: ListSettlementsParams | dict[str, Any] | None` **(Optional):** Query parameters such as `page`, `limit`, `status`, `from_` (serialized as `from`), and `to`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `list_settlement_transactions(reference, params=None, options=None)`

Retrieves a list of transactions associated with a specific settlement reference.

- **Endpoint:** `GET /api/transaction-service/external/v1/settlements/{reference}/transactions`
- `reference: str | SettlementReferenceObject | Mapping[str, Any]` **(Required):** Settlement reference string or dict containing `reference`.
- `params: ListSettlementTransactionsParams | dict[str, Any] | None` **(Optional):** Pagination query parameters (`page`, `limit`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Split Pages Resource (`paymish.resources.split_pages.SplitPages`)

#### `create_split_page(payload, options=None)`

Creates a new split page.

- **Endpoint:** `POST /api/transaction-service/external/v1/split-page`
- `payload: CreateSplitPagePayload | dict[str, Any]` **(Required):** Dict with required `name`, `type`, `currency`, `integration`, `domain`, and `active`, plus optional split configuration fields (`bearer_type`, `bearer_subaccount`, `is_dynamic`, `subaccounts`, `split_code`, etc.).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_all_split_pages(params, options=None)`

Retrieves a paginated list of all split pages with optional filters.

- **Endpoint:** `GET /api/transaction-service/external/v1/split-page/all`
- `params: GetAllSplitPagesParams | dict[str, Any]` **(Required):** Dict with required `page`, `limit`, and `sort`, plus optional `searchString`, `status`, `splitType`, and `category`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_split_page_by_id(identifier, options=None)` and `delete_split_page(identifier, options=None)`

Retrieves or deletes a split page by its unique identifier.

- **Endpoints:** `GET /api/transaction-service/external/v1/split-page/{id}` and `DELETE /api/transaction-service/external/v1/split-page/{id}`
- `identifier: SplitPageId | SplitPageIdObject | Mapping[str, Any]` **(Required):** Split page ID value or dict containing `id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `update_split_page(identifier, payload=None, options=None)`

Updates an existing split page by ID.

- **Endpoint:** `PUT /api/transaction-service/external/v1/split-page/{id}`
- `identifier` **(Required):** Split page ID value or dict containing `id` (which can also act as the payload when `payload` is omitted).
- `payload` **(Optional when `id` is inside `identifier`):** Update payload dict.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `add_subaccount_to_split_page(identifier, payload=None, options=None)` and `update_subaccount_in_split_page(identifier, payload=None, options=None)`

Adds or updates a subaccount on an existing split page.

- **Endpoints:** `POST /api/transaction-service/external/v1/split-page/{id}/subaccount/add` and `PUT /api/transaction-service/external/v1/split-page/{id}/subaccount/update`
- `identifier` **(Required):** Split page ID value or dict containing `id`.
- `payload` **(Required unless included in `identifier`):** Dict with `share` and `sub_account_id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `delete_subaccount_from_split_page(identifier, options=None)`

Deletes or removes a subaccount from a split page.

- **Endpoint:** `DELETE /api/transaction-service/external/v1/split-page/{id}/subaccount/delete`
- `identifier: SplitPageId | SplitPageIdObject | Mapping[str, Any]` **(Required):** Split page ID value or dict containing `id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Subaccounts Resource (`paymish.resources.subaccounts.Subaccounts`)

#### `create_subaccount(payload, options=None)`

Creates a new subaccount.

- **Endpoint:** `POST /api/transaction-service/external/v1/subaccounts/`
- `payload: CreateSubaccountPayload | dict[str, Any]` **(Required):** Dict with `business_name`, `account_number`, `percentage_charge`, `currency`, `bank`, and `account_name`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_all_subaccounts(params, options=None)`

Retrieves a paginated list of all subaccounts with required and optional filters.

- **Endpoint:** `GET /api/transaction-service/external/v1/subaccounts/all`
- `params: GetAllSubaccountsParams | dict[str, Any]` **(Required):** Dict with required `page`, `limit`, `sort`, and `sortKey`, plus optional `searchString`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_subaccount_by_id(identifier, options=None)`

Retrieves a subaccount by its unique identifier.

- **Endpoint:** `GET /api/transaction-service/external/v1/subaccounts/{id}`
- `identifier: SubaccountId | SubaccountIdObject | Mapping[str, Any]` **(Required):** Subaccount ID value or dict containing `id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `update_subaccount(identifier, payload=None, options=None)`

Updates an existing subaccount by ID.

- **Endpoint:** `PUT /api/transaction-service/external/v1/subaccounts/{id}`
- `identifier` **(Required):** Subaccount ID value or dict containing `id` (which can also serve as the payload when `payload` is omitted).
- `payload` **(Optional when `id` is inside `identifier`):** Update payload dict.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `delete_subaccount(identifier, options=None)`

Deletes a subaccount by its unique identifier.

- **Endpoint:** `DELETE /api/transaction-service/external/v1/subaccounts/{id}`
- `identifier: SubaccountId | SubaccountIdObject | Mapping[str, Any]` **(Required):** Subaccount ID value or dict containing `id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Subscription Resource (`paymish.resources.subscription.Subscription`)

#### `get_all_subscriptions(params=None, options=None)`

Retrieves a paginated list of all subscriptions with optional query filters.

- **Endpoint:** `GET /api/payment-service/external/v1/subscription/all`
- `params: GetAllSubscriptionsParams | dict[str, Any] | None` **(Optional):** Query parameters such as `page`, `limit`, `name`, `status`, `amount`, `expiry_start`, `expiry_end`, `sort`, and `order`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `create_subscription(payload, options=None)`

Creates a new subscription.

- **Endpoint:** `POST /api/payment-service/external/v1/subscription`
- `payload: CreateSubscriptionPayload | dict[str, Any]` **(Required):** Dict with `planId`, `planName`, `customerId`, `amount`, `nextPaymentDate`, `startDate`, `subscriptionCode`, `paymentCount`, `interval`, and `status`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_subscription_by_id(identifier, options=None)`

Retrieves a subscription by its unique ID.

- **Endpoint:** `GET /api/payment-service/external/v1/subscription/{id}`
- `identifier: SubscriptionId | SubscriptionIdObject | Mapping[str, Any]` **(Required):** Subscription ID value or dict containing `id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `update_subscription(identifier, payload=None, options=None)`

Updates an existing subscription by ID.

- **Endpoint:** `PUT /api/payment-service/external/v1/subscription/{id}`
- `identifier` **(Required):** Subscription ID value or dict containing `id` (which can also serve as the payload when `payload` is omitted).
- `payload` **(Optional when `id` is inside `identifier`):** Update payload dict.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `delete_subscription(identifier, options=None)`

Deletes a subscription by its unique ID.

- **Endpoint:** `DELETE /api/payment-service/external/v1/subscription/{id}`
- `identifier: SubscriptionId | SubscriptionIdObject | Mapping[str, Any]` **(Required):** Subscription ID value or dict containing `id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Transaction Customer Resource (`paymish.resources.transaction_customer.TransactionCustomer`)

#### `list_customers(params=None, options=None)`

Retrieves a paginated list of transaction customers.

- **Endpoint:** `GET /api/transaction-service/external/v1/customers`
- `params: ListTransactionCustomersParams | dict[str, Any] | None` **(Optional):** Query parameters such as `page`, `limit`, and `search`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `create_customer(payload, options=None)`

Creates a new customer in the transaction service.

- **Endpoint:** `POST /api/transaction-service/external/v1/customers`
- `payload: Mapping[str, Any]` **(Required):** Customer payload mapping.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_customer_by_id(identifier, options=None)`

Retrieves transaction customer details by ID.

- **Endpoint:** `GET /api/transaction-service/external/v1/customers/{id}`
- `identifier: TransactionCustomerId | TransactionCustomerIdentifierObject | Mapping[str, Any]` **(Required):** Customer ID value or dict containing `id` or `customerId`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `update_customer(identifier, payload, options=None)`

Updates an existing transaction customer by ID.

- **Endpoint:** `PUT /api/transaction-service/external/v1/customers/{id}`
- `identifier: TransactionCustomerId | TransactionCustomerIdentifierObject | Mapping[str, Any]` **(Required):** Customer ID value or dict containing `id` or `customerId`.
- `payload: Mapping[str, Any]` **(Required):** Update payload mapping.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Transaction Disputes Resource (`paymish.resources.transaction_disputes.TransactionDisputes`)

#### `list_disputes(options=None)`

Retrieves the list of transaction-level disputes.

- **Endpoint:** `GET /api/transaction-service/external/v1/disputes`
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `create_dispute(payload=None, options=None)`

Creates a new transaction-level dispute.

- **Endpoint:** `POST /api/transaction-service/external/v1/disputes`
- `payload: Mapping[str, Any] | None` **(Optional):** Dispute payload mapping (defaults to `{}`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_dispute_by_id(dispute_id, options=None)`

Retrieves a transaction-level dispute by its ID.

- **Endpoint:** `GET /api/transaction-service/external/v1/disputes/{id}`
- `dispute_id: TransactionDisputeId | TransactionDisputeIdentifierObject | Mapping[str, Any]` **(Required):** Dispute ID value or dict containing `disputeId` or `id`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `update_dispute(dispute_id, payload, options=None)`

Updates an existing transaction-level dispute by its ID.

- **Endpoint:** `PUT /api/transaction-service/external/v1/disputes/{id}`
- `dispute_id: TransactionDisputeId | TransactionDisputeIdentifierObject | Mapping[str, Any]` **(Required):** Dispute ID value or dict containing `disputeId` or `id`.
- `payload: Mapping[str, Any]` **(Required):** Update payload mapping.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Transaction Resource (`paymish.resources.transaction.Transaction`)

#### `get_documents(params, options=None)`

Retrieves a paginated list of transaction documents with required and optional query filters.

- **Endpoint:** `GET /api/transaction-service/external/v1/list`
- `params: GetTransactionDocumentsParams | dict[str, Any]` **(Required):** Dict with required `businessId`, `limit`, and `page`, plus optional filter parameters.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `transaction_with_card(payload, options=None)`, `transaction_with_ndd(payload, options=None)`, `transaction_with_qr(payload, options=None)`, `transaction_with_bank(payload, options=None)`, and `transaction_with_ussd(payload, options=None)`

Initiates transactions across card, NDD (Direct Debit), QR, bank, and USSD channels.

- **Endpoints:** `POST /api/transaction-service/external/v1/transaction-with-{card|ndd|qr|bank|ussd}`
- `payload` **(Required):** Channel-specific transaction payload dict.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_bank_list(params=None, options=None)`, `verify_bank_details(payload, options=None)`, `verify_ussd_transaction(payload, options=None)`, and `verify_account(payload, options=None)`

Retrieves available banks and verifies bank details, USSD transactions, or bank accounts.

- **Endpoints:** `GET /api/transaction-service/external/v1/bank-list`, `POST /api/transaction-service/external/v1/bank-verify`, `POST /api/transaction-service/external/v1/transaction-with-ussd-verify`, and `POST /api/transaction-service/external/v1/verify-account`
- `params` / `payload` **(Required/Optional):** Query parameters or verification payload dict.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `refund_transaction(payload, options=None)`, `get_refund_list(params, options=None)`, `get_refund_details(params, options=None)`, and `get_refund_by_reference(params, options=None)`

Initiates refunds and queries refund records by list filters, refund ID/reference, or refund reference.

- **Endpoints:** `POST /api/transaction-service/external/v1/refund-transaction`, `GET /api/transaction-service/external/v1/refund-list`, `GET /api/transaction-service/external/v1/refund-details`, and `GET /api/transaction-service/external/v1/refund-by-reference`
- `params` / `payload` **(Required):** Refund payload or query parameter dict (`from_` in `get_refund_list` serializes as `from`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_debit_accounts(params=None, options=None)` and `get_scheduled_transactions(params, options=None)`

Retrieves debit accounts with balances and scheduled transactions.

- **Endpoints:** `GET /api/transaction-service/external/v1/debit-accounts` and `GET /api/transaction-service/external/v1/scheduled-transactions`
- `params` **(Required/Optional):** Query parameters dict (`scheduleId` is required for `get_scheduled_transactions`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Transactions Resource (`paymish.resources.transactions.Transactions`)

#### `verify_transaction(reference, options=None)`

Verifies a transaction by its reference.

- **Endpoint:** `GET /api/transaction-service/external/v1/verify/{reference}`
- `reference: str` **(Required):** Non-empty transaction reference string.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_transaction_statistics(params=None, options=None)`

Retrieves transaction statistics.

- **Endpoint:** `GET /api/transaction-service/external/v1/listStatistics`
- `params: TransactionQueryParams | dict[str, Any] | None` **(Optional):** Query filters such as `businessId`, `from_` (serialized as `from`), `to`, and `status`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `export_transactions_csv(params=None, options=None)`

Exports transactions as a CSV list.

- **Endpoint:** `GET /api/transaction-service/external/v1/csv-list`
- `params: TransactionQueryParams | dict[str, Any] | None` **(Optional):** Query filters such as `businessId`, `from_` (serialized as `from`), `to`, and `status`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `list_pay_plus_banks(params=None, options=None)`

Lists PayPlus banks.

- **Endpoint:** `GET /api/transaction-service/external/v1/bank-list-payplus`
- `params: TransactionQueryParams | dict[str, Any] | None` **(Optional):** Optional query filter parameters.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `fetch_transaction(tx_id, options=None)`

Fetches a transaction by its ID.

- **Endpoint:** `GET /api/transaction-service/external/v1/fetch/{id}`
- `tx_id: TransactionId` **(Required):** Transaction ID (`int` or `str`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Transfer Resource (`paymish.resources.transfer.Transfer`)

#### `get_all_banks(params=None, options=None)`

Retrieves the list of banks for transfers.

- **Endpoint:** `GET /api/transaction-service/external/v1/transfer/all-banks`
- `params: Mapping[str, Any] | None` **(Optional):** Query filter parameters.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `create_single_transfer(payload, options=None)`

Initiates a single transfer to a user.

- **Endpoint:** `POST /api/transaction-service/external/v1/transfer/create-single-transfer`
- `payload: CreateSingleTransferPayload | dict[str, Any]` **(Required):** Dict with required `amount`, `bankCode`, `accountNumber`, `accountName`, `emailAddress`, and `transferReference`, plus optional `bankName` and `transferNote`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_transfer_list(params, options=None)`

Retrieves a paginated list of transfers with required and optional query filters.

- **Endpoint:** `GET /api/transaction-service/external/v1/transfer/get-transfer-list`
- `params: GetTransferListParams | dict[str, Any]` **(Required):** Dict with required `businessId`, `limit`, and `page`, plus optional `transferReference` and `status`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_balance(params, options=None)`

Retrieves the transfer balance for a business.

- **Endpoint:** `GET /api/transaction-service/external/v1/transfer/balance`
- `params: GetTransferBalanceParams | dict[str, Any]` **(Required):** Dict containing `businessId`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_transfer_details(params, options=None)`

Retrieves transfer details.

- **Endpoint:** `GET /api/transaction-service/external/v1/transfer/transfer-details`
- `params: GetTransferDetailsParams | dict[str, Any]` **(Required):** Dict containing `transferCode`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `submit_bulk_transfer(payload, options=None)`

Submits a bulk transfer.

- **Endpoint:** `POST /api/transaction-service/external/v1/transfer/submit-bulk-transfer`
- `payload: SubmitBulkTransferPayload | dict[str, Any]` **(Required):** Dict with `debitBankCode`, `debitAccountNumber`, and `data` list of transfer items.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Transfers Resource (`paymish.resources.transfers.Transfers`)

#### `list_transfers(params=None, options=None)`

Retrieves a list of transfers.

- **Endpoint:** `GET /api/transaction-service/external/v1/get-transfer-list`
- `params: TransfersListParams | dict[str, Any] | None` **(Optional):** Optional query parameters (`businessId`, `page`, `limit`, `status`, `transferReference`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `list_recipients(params=None, options=None)`

Retrieves a list of recipients.

- **Endpoint:** `GET /api/transaction-service/external/v1/get-recipient-list`
- `params: TransfersListParams | dict[str, Any] | None` **(Optional):** Optional query parameters (`businessId`, `page`, `limit`, `status`, `transferReference`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Utility Resource (`paymish.resources.utility.Utility`)

#### `fetch_biller_groups(params=None, options=None)`

Fetches utility biller groups.

- **Endpoint:** `GET /api/payment-service/external/v1/utility/biller-groups`
- `params: Mapping[str, Any] | None` **(Optional):** Optional query filter parameters.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `fetch_billers_by_group_id(group_id, options=None)`

Fetches billers by biller group ID.

- **Endpoint:** `GET /api/payment-service/external/v1/utility/billers/group/{groupId}`
- `group_id: UtilityEntityId` **(Required):** Biller group ID (`int` or `str`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `fetch_packages_by_biller_id(biller_id, options=None)`

Fetches packages by biller ID.

- **Endpoint:** `GET /api/payment-service/external/v1/utility/packages/biller/{billerId}`
- `biller_id: UtilityEntityId` **(Required):** Biller ID (`int` or `str`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `customer_lookup(payload=None, options=None)` and `process_payment(payload=None, options=None)`

Looks up utility customer details or processes a utility payment.

- **Endpoints:** `POST /api/payment-service/external/v1/utility/transactions/customer-lookup` and `POST /api/payment-service/external/v1/utility/transactions/process-payment`
- `payload: Mapping[str, Any] | None` **(Optional):** Customer lookup or utility payment payload dict.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `payment_lookup(params, options=None)`

Performs a payment lookup for utilities by payment reference.

- **Endpoint:** `GET /api/payment-service/external/v1/utility/transactions/payment-lookup`
- `params: UtilityPaymentLookupParams | Mapping[str, Any]` **(Required):** Dict containing non-empty `paymentReference`.
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

### Virtual Accounts Resource (`paymish.resources.virtual_accounts.VirtualAccounts`)

#### `list_virtual_accounts(params=None, options=None)`

Retrieves a list of virtual accounts.

- **Endpoint:** `GET /api/transaction-service/external/v1/virtual-accounts`
- `params: ListVirtualAccountsParams | Mapping[str, Any] | None` **(Optional):** Optional query parameters (`page`, `limit`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `create_virtual_account(payload=None, options=None)`

Creates a virtual account.

- **Endpoint:** `POST /api/transaction-service/external/v1/virtual-accounts`
- `payload: CreateVirtualAccountPayload | Mapping[str, Any] | None` **(Optional):** Virtual account payload dict (`customerId`, `accountName`, `currency`, `bankCode`, `isLive`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `get_virtual_account(account_id, options=None)`

Retrieves virtual account details by ID.

- **Endpoint:** `GET /api/transaction-service/external/v1/virtual-accounts/{id}`
- `account_id: VirtualAccountId` **(Required):** Virtual account ID (`str` or `int`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

#### `update_virtual_account(account_id, payload=None, options=None)`

Updates a virtual account by ID.

- **Endpoint:** `PUT /api/transaction-service/external/v1/virtual-accounts/{id}`
- `account_id: VirtualAccountId` **(Required):** Virtual account ID (`str` or `int`).
- `payload: UpdateVirtualAccountPayload | Mapping[str, Any] | None` **(Optional):** Update payload dict (`accountName`, `active`, `isLive`).
- `options: dict[str, Any] | None` **(Optional):** Request options or custom headers passed to `HttpClient.request`.
- **Returns:** `dict[str, Any]` API response payload.

---

## Error Handling

Non-2xx HTTP responses, JSON payloads with `"status": "error"`, non-JSON responses, and exhausted timeouts raise `PaymishError`:

```python
from paymish.client import HttpClient
from paymish.exceptions import PaymishError

client = HttpClient()

try:
    client.request("GET", "/v1/example")
except PaymishError as exc:
    print(exc.status_code)  # HTTP status code (e.g., 400, 401, 408, 422, 500)
    print(exc.message)  # Human-readable error message
    print(exc.errors)  # Server error details or timeout metadata
    print(exc.request_data)  # Sanitized request payload (when request_data is provided)
```

---

## Development, Testing & Linting

Run unit tests and lint checks from the project root with `.venv` active:

```bash
python -m pytest
ruff check .
ruff format --check .
```

---

## License

This project is licensed under the [ISC](https://www.isc.org/) License.
