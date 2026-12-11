import time
import uuid
from typing import Any
from urllib.parse import urlparse

import requests

from .exceptions import PaymishError

_STATE_CHANGING_METHODS = {"POST", "PUT", "PATCH"}
_ALLOWED_SCHEMES = {"http", "https"}


class HttpClient:
    def __init__(
        self,
        base_url: str = "https://api.paymish.com",
        timeout: float = 10.0,
        max_retries: int = 3,
        retry_delay_ms: int = 500,
    ) -> None:
        self.base_url = self._validate_and_normalize_base_url(base_url)
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_delay_ms = retry_delay_ms

    def _validate_and_normalize_base_url(self, url_string: str) -> str:
        """Validates and normalizes the provided base_url."""
        if not isinstance(url_string, str) or not url_string.strip():
            raise ValueError("Invalid base_url: Base URL must be a non-empty string.")

        parsed = urlparse(url_string.strip())

        if parsed.scheme not in _ALLOWED_SCHEMES:
            raise ValueError(
                f'Invalid base_url scheme "{parsed.scheme}". Only "http" and "https" are allowed.'
            )

        if not parsed.netloc:
            raise ValueError("Invalid base_url: Missing hostname.")

        return url_string.strip().rstrip("/")

    def _sleep(self, delay_ms: float) -> None:
        """Delays execution for exponential backoff."""
        time.sleep(delay_ms / 1000.0)

    def request(
        self,
        method: str,
        endpoint: str,
        body: Any = None,
        options: dict[str, Any] | None = None,
        custom_timeout: float | None = None,
    ) -> dict[str, Any]:
        """Sends an outbound HTTP request with idempotency, retries, and error normalization."""
        url = f"{self.base_url}{endpoint}"
        opts = options or {}

        # Support passing either
        # {"headers": ..., "idempotency_key": ..., "custom_timeout": ...}
        # or a plain dictionary of headers directly.
        has_structured_opts = any(
            key in opts
            for key in (
                "headers",
                "idempotency_key",
                "idempotencyKey",
                "custom_timeout",
                "customTimeout",
            )
        )
        raw_headers = opts.get("headers", {}) if has_structured_opts else opts

        request_headers: dict[str, str] = {}
        if isinstance(raw_headers, dict):
            for key, value in raw_headers.items():
                if isinstance(value, str):
                    request_headers[key] = value

        raw_timeout = (
            custom_timeout
            if custom_timeout is not None
            else opts.get("custom_timeout", opts.get("customTimeout", self.timeout))
        )
        timeout_sec = float(raw_timeout)

        explicit_idempotency = (
            opts.get("idempotency_key")
            or opts.get("idempotencyKey")
            or request_headers.get("Idempotency-Key")
            or request_headers.get("idempotency-key")
        )
        is_state_changing = method.upper() in _STATE_CHANGING_METHODS
        idempotency_key = (
            explicit_idempotency
            if explicit_idempotency
            else (f"sdk_auto_{uuid.uuid4()}" if is_state_changing else None)
        )

        # Detect multipart/file uploads if caller passes a files
        # dict or requests-style multipart body
        multipart_data: Any = None
        multipart_files: Any = None
        is_multipart = False

        if isinstance(body, dict) and isinstance(body.get("files"), dict):
            is_multipart = True
            multipart_data = body.get("data")
            multipart_files = body["files"]

        final_headers: dict[str, str] = {}
        if not is_multipart:
            final_headers["Content-Type"] = "application/json"
        final_headers.update(request_headers)

        if idempotency_key:
            final_headers["Idempotency-Key"] = idempotency_key

        attempt = 0

        while attempt <= self.max_retries:
            attempt += 1

            request_kwargs: dict[str, Any] = {
                "method": method.upper(),
                "url": url,
                "headers": final_headers,
                "timeout": timeout_sec,
            }

            if body is not None:
                if is_multipart:
                    if multipart_data is not None:
                        request_kwargs["data"] = multipart_data
                    request_kwargs["files"] = multipart_files
                elif isinstance(body, (str, bytes)):
                    request_kwargs["data"] = body
                else:
                    request_kwargs["json"] = body

            try:
                response = requests.request(**request_kwargs)
                content_type = response.headers.get("Content-Type", "")
                is_json = "application/json" in content_type.lower()

                if is_json:
                    data: dict[str, Any] = response.json()
                else:
                    raw_text = response.text

                    if response.status_code >= 500 and attempt <= self.max_retries:
                        delay_ms = self.retry_delay_ms * (2 ** (attempt - 1))
                        self._sleep(delay_ms)
                        continue

                    raise PaymishError(
                        f"HTML or Non-JSON response received from server "
                        f"({response.status_code} {response.reason})",
                        response.status_code,
                        {"rawResponseBody": raw_text[:500]},
                        body,
                    )

                if response.status_code >= 500 and attempt <= self.max_retries:
                    delay_ms = self.retry_delay_ms * (2 ** (attempt - 1))
                    self._sleep(delay_ms)
                    continue

                if not response.ok or data.get("status") == "error":
                    raw_message = data.get("message")
                    message = (
                        raw_message
                        if isinstance(raw_message, str) and raw_message.strip()
                        else "An error occurred during the request."
                    )
                    raise PaymishError(message, response.status_code, data.get("errors"), body)

                return data

            except requests.Timeout as exc:
                if attempt <= self.max_retries:
                    delay_ms = self.retry_delay_ms * (2 ** (attempt - 1))
                    self._sleep(delay_ms)
                    continue

                raise PaymishError(
                    f"Request timed out after {timeout_sec} s",
                    408,
                    {"timeout": True},
                    body,
                ) from exc
            except PaymishError:
                raise

        raise PaymishError(f"Request failed after {self.max_retries + 1} attempts", 500, None, body)
