from paymish.exceptions import PaymishError


class TestPaymishError:
    def test_sets_attributes_and_sanitizes_request_data(self) -> None:
        err = PaymishError(
            message="Invalid credentials",
            status_code=401,
            errors=[{"field": "api_key", "message": "Invalid key"}],
            request_data={"api_key": "sk_live_secret_12345", "amount": 2500},
        )

        assert isinstance(err, Exception)
        assert str(err) == "Invalid credentials"
        assert err.message == "Invalid credentials"
        assert err.status_code == 401
        assert err.errors == [{"field": "api_key", "message": "Invalid key"}]
        assert err.request_data == {
            "api_key": "sk_l***[REDACTED]",
            "amount": 2500,
        }

    def test_defaults_optional_fields_to_none(self) -> None:
        err = PaymishError("Server error", 500)

        assert err.message == "Server error"
        assert err.status_code == 500
        assert err.errors is None
        assert err.request_data is None
