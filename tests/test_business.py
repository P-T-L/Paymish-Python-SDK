from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.business import Business, CreateBusinessPayload


class TestBusinessResource:
    def test_change_mode_accepts_boolean_and_dict_payloads(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"isLive": True}}
        business = Business(client)

        business.change_mode(True, options={"idempotency_key": "idem_mode_1"})
        client.request.assert_called_with(
            "POST",
            "/api/user-service/external/v1/change-business-mode",
            body={"isLive": True},
            options={"idempotency_key": "idem_mode_1"},
        )

        business.change_mode({"isLive": False})
        client.request.assert_called_with(
            "POST",
            "/api/user-service/external/v1/change-business-mode",
            body={"isLive": False},
            options=None,
        )

    @pytest.mark.parametrize("bad_payload", [None, {}, {"isLive": "true"}, {"isLive": 1}, "live"])
    def test_change_mode_rejects_non_boolean_is_live(self, bad_payload: object) -> None:
        client = MagicMock(spec=HttpClient)
        business = Business(client)

        with pytest.raises(ValueError, match="isLive"):
            business.change_mode(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_get_details_sends_get_request(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"businessName": "Acme Ltd"}}
        business = Business(client)
        options = {"headers": {"Authorization": "Bearer tok_123"}}

        result = business.get_details(options=options)

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "GET",
            "/api/user-service/external/v1/get-business-detail",
            body=None,
            options=options,
        )

    def test_create_business_sends_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": "biz_1"}}
        business = Business(client)
        payload: CreateBusinessPayload = {
            "countryId": 1,
            "businessName": "Paymish Demo",
            "businessCategory": 4,
            "businessDescription": "Payment operations",
        }

        result = business.create_business(payload, options={"custom_timeout": 5.0})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/user-service/external/v1/add-new-business",
            body=payload,
            options={"custom_timeout": 5.0},
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"countryId": 1, "businessName": "Acme"},
            {"countryId": 1, "businessCategory": 2},
            {"businessName": "Acme", "businessCategory": 2},
            {"countryId": 1, "businessName": "", "businessCategory": 2},
        ],
    )
    def test_create_business_requires_mandatory_fields(
        self, bad_payload: dict[str, object]
    ) -> None:
        client = MagicMock(spec=HttpClient)
        business = Business(client)

        with pytest.raises(ValueError, match="countryId.*businessName.*businessCategory"):
            business.create_business(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_list_businesses_sends_get_request(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        business = Business(client)

        result = business.list_businesses()

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "GET",
            "/api/user-service/external/v1/business-list",
            body=None,
            options=None,
        )
