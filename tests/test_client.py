from unittest.mock import MagicMock, patch

import pytest
import requests

from paymish.client import HttpClient
from paymish.exceptions import PaymishError


def _make_response(
    *,
    status_code: int = 200,
    reason: str = "OK",
    headers: dict[str, str] | None = None,
    json_data: dict | None = None,
    text: str = "",
) -> MagicMock:
    """Build a mock requests.Response object."""
    response = MagicMock()
    response.status_code = status_code
    response.reason = reason
    response.ok = 200 <= status_code < 300
    response.headers = headers if headers is not None else {"Content-Type": "application/json"}
    response.text = text
    if json_data is not None:
        response.json.return_value = json_data
    return response


class TestHttpClientInitAndBaseUrl:
    def test_defaults_and_trailing_slash_normalization(self) -> None:
        client = HttpClient(base_url="https://api.paymish.com///")
        assert client.base_url == "https://api.paymish.com"
        assert client.timeout == 10.0
        assert client.max_retries == 3
        assert client.retry_delay_ms == 500

    @pytest.mark.parametrize(
        "bad_url", ["", "   ", "not-a-url", "ftp://api.paymish.com", "https://"]
    )
    def test_rejects_invalid_base_url(self, bad_url: str) -> None:
        with pytest.raises(ValueError):
            HttpClient(base_url=bad_url)


class TestHttpClientRequestsAndHeaders:
    @patch("paymish.client.requests.request")
    def test_successful_get_request(self, mock_request: MagicMock) -> None:
        mock_request.return_value = _make_response(
            json_data={"status": "success", "data": {"id": 1}}
        )
        client = HttpClient(base_url="https://api.paymish.com")

        result = client.request("GET", "/v1/banks")

        assert result == {"status": "success", "data": {"id": 1}}
        mock_request.assert_called_once()
        kwargs = mock_request.call_args.kwargs
        assert kwargs["method"] == "GET"
        assert kwargs["url"] == "https://api.paymish.com/v1/banks"
        assert kwargs["headers"]["Content-Type"] == "application/json"
        assert "Idempotency-Key" not in kwargs["headers"]
        assert kwargs["timeout"] == 10.0

    @patch("paymish.client.requests.request")
    def test_auto_generates_idempotency_key_on_post(self, mock_request: MagicMock) -> None:
        mock_request.return_value = _make_response(json_data={"status": "success"})
        client = HttpClient(base_url="https://api.paymish.com")

        client.request("POST", "/v1/transfers", body={"amount": 5000})

        headers = mock_request.call_args.kwargs["headers"]
        assert "Idempotency-Key" in headers
        assert headers["Idempotency-Key"].startswith("sdk_auto_")
        assert mock_request.call_args.kwargs["json"] == {"amount": 5000}

    @patch("paymish.client.requests.request")
    def test_preserves_explicit_idempotency_key_and_custom_timeout(
        self, mock_request: MagicMock
    ) -> None:
        mock_request.return_value = _make_response(json_data={"status": "success"})
        client = HttpClient(base_url="https://api.paymish.com", timeout=10.0)

        client.request(
            "POST",
            "/v1/transfers",
            body={"amount": 1000},
            options={
                "idempotency_key": "idem_custom_123",
                "headers": {"Authorization": "Bearer tok"},
            },
            custom_timeout=2.5,
        )

        kwargs = mock_request.call_args.kwargs
        assert kwargs["headers"]["Idempotency-Key"] == "idem_custom_123"
        assert kwargs["headers"]["Authorization"] == "Bearer tok"
        assert kwargs["timeout"] == 2.5

    @patch("paymish.client.requests.request")
    def test_multipart_body_omits_default_json_content_type(self, mock_request: MagicMock) -> None:
        mock_request.return_value = _make_response(json_data={"status": "success"})
        client = HttpClient(base_url="https://api.paymish.com")
        payload = {"data": {"doc_type": "passport"}, "files": {"file": ("id.png", b"imgbytes")}}

        client.request("POST", "/v1/uploads", body=payload)

        kwargs = mock_request.call_args.kwargs
        assert "Content-Type" not in kwargs["headers"]
        assert kwargs["data"] == {"doc_type": "passport"}
        assert kwargs["files"] == {"file": ("id.png", b"imgbytes")}
        assert "json" not in kwargs


class TestHttpClientRetriesAndErrors:
    @patch.object(HttpClient, "_sleep")
    @patch("paymish.client.requests.request")
    def test_retries_5xx_with_exponential_backoff_then_succeeds(
        self, mock_request: MagicMock, mock_sleep: MagicMock
    ) -> None:
        mock_request.side_effect = [
            _make_response(
                status_code=503, reason="Service Unavailable", json_data={"status": "error"}
            ),
            _make_response(status_code=502, reason="Bad Gateway", json_data={"status": "error"}),
            _make_response(status_code=200, json_data={"status": "success", "data": {"ok": True}}),
        ]
        client = HttpClient(base_url="https://api.paymish.com", max_retries=3, retry_delay_ms=200)

        result = client.request("GET", "/v1/status")

        assert result == {"status": "success", "data": {"ok": True}}
        assert mock_request.call_count == 3
        assert [call.args[0] for call in mock_sleep.call_args_list] == [200, 400]

    @patch.object(HttpClient, "_sleep")
    @patch("paymish.client.requests.request")
    def test_non_json_4xx_raises_paymish_error_without_retry(
        self, mock_request: MagicMock, mock_sleep: MagicMock
    ) -> None:
        mock_request.return_value = _make_response(
            status_code=400,
            reason="Bad Request",
            headers={"Content-Type": "text/html"},
            text="<html>Bad Request</html>",
        )
        client = HttpClient(base_url="https://api.paymish.com", max_retries=3)

        with pytest.raises(PaymishError) as exc_info:
            client.request("GET", "/v1/invalid")

        assert exc_info.value.status_code == 400
        assert mock_request.call_count == 1
        mock_sleep.assert_not_called()

    @patch.object(HttpClient, "_sleep")
    @patch("paymish.client.requests.request")
    def test_timeout_exhausts_retries_and_chains_exception(
        self, mock_request: MagicMock, mock_sleep: MagicMock
    ) -> None:
        timeout_exc = requests.ReadTimeout("timed out")
        mock_request.side_effect = timeout_exc
        client = HttpClient(
            base_url="https://api.paymish.com", timeout=1.5, max_retries=2, retry_delay_ms=100
        )

        with pytest.raises(PaymishError) as exc_info:
            client.request("GET", "/v1/slow")

        assert exc_info.value.status_code == 408
        assert exc_info.value.__cause__ is timeout_exc
        assert mock_request.call_count == 3
        assert [call.args[0] for call in mock_sleep.call_args_list] == [100, 200]

    @patch("paymish.client.requests.request")
    def test_api_error_payload_raises_paymish_error(self, mock_request: MagicMock) -> None:
        mock_request.return_value = _make_response(
            status_code=422,
            json_data={
                "status": "error",
                "message": "Insufficient balance",
                "errors": [{"field": "amount", "issue": "exceeds balance"}],
            },
        )
        client = HttpClient(base_url="https://api.paymish.com")

        with pytest.raises(PaymishError) as exc_info:
            client.request("POST", "/v1/transfers", body={"amount": 999999})

        assert str(exc_info.value) == "Insufficient balance"
        assert exc_info.value.status_code == 422
        assert mock_request.call_count == 1
