# Paymish Python SDK

The Python SDK for integrating with the **Paymish API**, built around `requests`, type annotations, a `src/` package layout, and `setuptools`.

**Official Developer API docs:** https://docs.paymish.com/

**Official Swagger API docs:** https://api.paymish.com/api/user-service/external/v1/docs/

---

## Current Status

Core transport, error normalization, and payload sanitization are implemented and covered by unit tests:

- `HttpClient` (`paymish.client`) — base URL validation/normalization, JSON/raw/multipart request handling, automatic idempotency keys, exponential backoff retries on `5xx` and timeouts, and `PaymishError` normalization.
- `PaymishError` (`paymish.exceptions`) — structured API/transport error carrying `message`, `status_code`, `errors`, and sanitized `request_data`.
- `sanitize` (`paymish._utils.sanitize`) — recursive redaction of sensitive keys and token/secret patterns.

Resource modules are being ported incrementally and will be documented in **API Reference** as they are added.

---

## Features

- **Resilient HTTP Engine:** Automatic retries with exponential backoff (`retry_delay_ms * 2^(attempt - 1)`) for transient `5xx` responses and request timeouts.
- **Automatic Idempotency:** Generates `Idempotency-Key` headers (`sdk_auto_<uuid>`) for state-changing requests (`POST`, `PUT`, `PATCH`) unless an explicit key is provided.
- **Flexible Request Payloads:** Supports JSON bodies, raw `str`/`bytes` bodies, and multipart `data` + `files` uploads (omitting the default `application/json` `Content-Type` for multipart requests).
- **Data Sanitization:** Redacts sensitive fields (such as API keys, tokens, passwords, and authorization headers) and matching token/secret strings on `PaymishError.request_data`.
- **Developer Tooling:** Configured for `pytest` unit testing and `ruff` linting/formatting.

---

## Installation

Clone the repository and install in editable mode from the project root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

> **Requirement:** Python `>= 3.11` is targeted in `pyproject.toml`, with `requests` as the runtime HTTP dependency.

---

## Quick Start

```python
from paymish.client import HttpClient
from paymish.exceptions import PaymishError

client = HttpClient(
    base_url="[https://api.paymish.com](https://api.paymish.com)",  # Optional (default: "[https://api.paymish.com](https://api.paymish.com)")
    timeout=10.0,  # Optional request timeout in seconds (default: 10.0)
    max_retries=3,  # Optional max retries on 5xx and timeouts (default: 3)
    retry_delay_ms=500,  # Optional initial backoff delay in ms (default: 500)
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

Resource wrappers (such as auth, banks, and transfers) will be documented here as they are ported.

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
    print(exc.status_code)   # HTTP status code (e.g., 400, 401, 408, 422, 500)
    print(exc.message)       # Human-readable error message
    print(exc.errors)        # Server error details or timeout metadata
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
