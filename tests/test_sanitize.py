import pytest

from paymish._utils.sanitize import SENSITIVE_KEYS, sanitize


class TestSanitize:
    @pytest.mark.parametrize("falsy_value", [None, "", {}, [], (), 0, False])
    def test_returns_falsy_values_unchanged(self, falsy_value: object) -> None:
        assert sanitize(falsy_value) == falsy_value

    def test_redacts_secret_key_and_jwt_in_strings(self) -> None:
        jwt_token = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjMifQ.signature123"
        raw = f"Bearer {jwt_token} and key sk_live_abc123XYZ_999"

        result = sanitize(raw)

        assert result == "Bearer [REDACTED] and key [REDACTED]"

    def test_leaves_plain_strings_and_non_sensitive_primitives_untouched(self) -> None:
        assert sanitize("hello world") == "hello world"
        assert sanitize(42) == 42
        assert sanitize(3.14) == 3.14
        assert sanitize(True) is True

    @pytest.mark.parametrize("sensitive_key", SENSITIVE_KEYS)
    def test_redacts_short_and_long_sensitive_string_values(self, sensitive_key: str) -> None:
        short_payload = {sensitive_key: "12345678"}  # len == 8 -> not > 8
        long_payload = {sensitive_key: "abcdefghij"}  # len == 10 -> > 8

        assert sanitize(short_payload) == {sensitive_key: "[REDACTED]"}
        assert sanitize(long_payload) == {sensitive_key: "abcd***[REDACTED]"}

    def test_case_insensitive_and_substring_key_matching(self) -> None:
        payload = {
            "Authorization": "Bearer_secret_token_value",
            "user_api_key_v2": "short",
        }

        result = sanitize(payload)

        assert result == {
            "Authorization": "Bear***[REDACTED]",
            "user_api_key_v2": "[REDACTED]",
        }

    def test_deeply_sanitizes_nested_dicts_lists_and_tuples(self) -> None:
        nested = {
            "customer": {"email": "dev@example.com", "api_key": "pk_test_123456789"},
            "items": [
                {"secret_key": "sk_test_987654321"},
                ("token_xyz", {"password": "pw"}),
            ],
        }

        sanitized = sanitize(nested)

        assert isinstance(sanitized["items"][1], tuple)
        assert sanitized == {
            "customer": {"email": "dev@example.com", "api_key": "pk_t***[REDACTED]"},
            "items": [
                {"secret_key": "sk_t***[REDACTED]"},
                ("token_xyz", {"password": "[REDACTED]"}),
            ],
        }
