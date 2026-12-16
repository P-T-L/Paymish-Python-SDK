from typing import Any
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.recipients import Recipients


class TestRecipientsResource:
    def test_get_recipient_list_sends_required_and_optional_params(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        recipients = Recipients(client)

        recipients.get_recipient_list(
            {
                "businessId": 12,
                "limit": 20,
                "page": 1,
                "status": True,
                "searchRecipientAccountName": "Ada",
            },
            options={"idempotency_key": "idem_rec_1"},
        )

        client.request.assert_called_once_with(
            "GET",
            "/api/transaction-service/external/v1/transfer/get-recipient-list?businessId=12&limit=20&page=1&status=true&searchRecipientAccountName=Ada",
            body=None,
            options={"idempotency_key": "idem_rec_1"},
        )

    @pytest.mark.parametrize(
        "bad_params",
        [
            {},
            {"businessId": 12, "limit": 20},
            {"businessId": "", "limit": 20, "page": 1},
            {"businessId": True, "limit": 20, "page": 1},
            {"businessId": 12, "limit": True, "page": 1},
        ],
    )
    def test_get_recipient_list_requires_business_id_limit_and_page(
        self, bad_params: dict[str, Any]
    ) -> None:
        client = MagicMock(spec=HttpClient)
        recipients = Recipients(client)

        with pytest.raises(ValueError, match="businessId.*limit.*page"):
            recipients.get_recipient_list(bad_params)

        client.request.assert_not_called()

    @pytest.mark.parametrize(
        "identifier,expected_code",
        [
            ("RCP_123", "RCP_123"),
            ({"recipientCode": "RCP_456"}, "RCP_456"),
        ],
    )
    def test_get_recipient_details_accepts_code_or_dict(
        self, identifier: Any, expected_code: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {
            "status": "success",
            "data": {"recipientCode": expected_code},
        }
        recipients = Recipients(client)

        recipients.get_recipient_details(identifier)

        client.request.assert_called_once_with(
            "GET",
            f"/api/transaction-service/external/v1/transfer/get-recipient-details?recipientCode={expected_code}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_code", ["", "   ", None, 123, False, {}])
    def test_get_recipient_details_rejects_invalid_code(self, bad_code: Any) -> None:
        client = MagicMock(spec=HttpClient)
        recipients = Recipients(client)

        with pytest.raises(ValueError, match="recipientCode"):
            recipients.get_recipient_details(bad_code)

        client.request.assert_not_called()

    @pytest.mark.parametrize(
        "identifier,expected_id",
        [
            (77, "77"),
            ("rec_88", "rec_88"),
            ({"recipientId": 99}, "99"),
            ({"recipientId": "rec_100"}, "rec_100"),
        ],
    )
    def test_delete_recipient_sends_delete_request(self, identifier: Any, expected_id: str) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        recipients = Recipients(client)

        recipients.delete_recipient(identifier)

        client.request.assert_called_once_with(
            "DELETE",
            f"/api/transaction-service/external/v1/transfer/recipient?recipientId={expected_id}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_id", ["", "   ", None, False, {}])
    def test_delete_recipient_rejects_invalid_id(self, bad_id: Any) -> None:
        client = MagicMock(spec=HttpClient)
        recipients = Recipients(client)

        with pytest.raises(ValueError, match="recipientId"):
            recipients.delete_recipient(bad_id)

        client.request.assert_not_called()

    def test_blacklist_recipient_sends_post_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        recipients = Recipients(client)

        recipients.blacklist_recipient(
            {"recipientId": 99, "isBlackListed": True, "ignored": "extra"}
        )

        client.request.assert_called_once_with(
            "POST",
            "/api/transaction-service/external/v1/transfer/blacklist-recipient",
            body={"recipientId": 99, "isBlackListed": True},
            options=None,
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"recipientId": 99},
            {"isBlackListed": True},
            {"recipientId": False, "isBlackListed": True},
            {"recipientId": 99, "isBlackListed": "yes"},
        ],
    )
    def test_blacklist_recipient_validates_payload(self, bad_payload: dict[str, Any]) -> None:
        client = MagicMock(spec=HttpClient)
        recipients = Recipients(client)

        with pytest.raises(ValueError, match="recipientId.*isBlackListed"):
            recipients.blacklist_recipient(bad_payload)

        client.request.assert_not_called()
