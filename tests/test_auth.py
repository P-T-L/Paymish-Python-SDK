from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.auth import Auth


class TestAuthResource:
    def test_generate_token_sends_expected_request(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {
            "status": "success",
            "data": {"token": "tok_123", "token_type": "Bearer"},
        }
        auth = Auth(client)
        options = {"idempotency_key": "idem_auth_1"}

        result = auth.generate_token(
            {"public_key": "pk_test_123", "secret_key": "sk_test_456"},
            options=options,
        )

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/user-service/external/v1/generate-token",
            body={"public_key": "pk_test_123", "secret_key": "sk_test_456"},
            options=options,
        )

    @pytest.mark.parametrize(
        "bad_credentials",
        [
            {},
            {"public_key": "pk_test_123"},
            {"secret_key": "sk_test_456"},
            {"public_key": "", "secret_key": "sk_test_456"},
            {"public_key": "pk_test_123", "secret_key": ""},
        ],
    )
    def test_generate_token_requires_both_keys(self, bad_credentials: dict[str, str]) -> None:
        client = MagicMock(spec=HttpClient)
        auth = Auth(client)

        with pytest.raises(ValueError, match="public_key and secret_key"):
            auth.generate_token(bad_credentials)  # type: ignore[arg-type]

        client.request.assert_not_called()
