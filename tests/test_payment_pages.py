from io import BytesIO
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.payment_pages import DeletePagePayload, PaymentPages, UpdatePageStatusPayload


class TestPaymentPagesResource:
    def test_check_custom_link_exists_sends_post_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"exists": False}}
        pages = PaymentPages(client)

        result = pages.check_custom_link_exists({"customLink": "summer-gala"})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/payment-service/external/v1/payment-pages/custom-link-check-exist",
            body={"customLink": "summer-gala"},
            options=None,
        )

    @pytest.mark.parametrize("bad_payload", [{}, {"customLink": ""}, None])
    def test_check_custom_link_exists_requires_custom_link(self, bad_payload: object) -> None:
        client = MagicMock(spec=HttpClient)
        pages = PaymentPages(client)

        with pytest.raises(ValueError, match="customLink"):
            pages.check_custom_link_exists(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_create_payment_page_without_image_sends_form_fields(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": 10}}
        pages = PaymentPages(client)

        pages.create_payment_page({"businessId": 3, "pageName": "VIP Tickets"})

        client.request.assert_called_once_with(
            "POST",
            "/api/payment-service/external/v1/payment-pages/create-pages",
            body={"businessId": "3", "pageName": "VIP Tickets"},
            options=None,
        )

    def test_create_payment_page_with_image_sends_multipart(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": 11}}
        pages = PaymentPages(client)
        banner = BytesIO(b"png-bytes")

        pages.create_payment_page({"businessId": 3, "pageName": "Merch Store", "image": banner})

        client.request.assert_called_once_with(
            "POST",
            "/api/payment-service/external/v1/payment-pages/create-pages",
            body={
                "data": {"businessId": "3", "pageName": "Merch Store"},
                "files": {"image": banner},
            },
            options=None,
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"businessId": 3},
            {"pageName": "VIP Tickets"},
            {"businessId": None, "pageName": "VIP Tickets"},
            {"businessId": True, "pageName": "VIP Tickets"},
            {"businessId": 3, "pageName": ""},
        ],
    )
    def test_create_payment_page_requires_business_id_and_page_name(
        self, bad_payload: dict[str, object]
    ) -> None:
        client = MagicMock(spec=HttpClient)
        pages = PaymentPages(client)

        with pytest.raises(ValueError, match="businessId.*pageName"):
            pages.create_payment_page(bad_payload)

        client.request.assert_not_called()

    def test_get_payment_pages_omits_query_when_empty(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        pages = PaymentPages(client)

        pages.get_payment_pages()

        client.request.assert_called_once_with(
            "GET",
            "/api/payment-service/external/v1/payment-pages/get-pages",
            body=None,
            options=None,
        )

    def test_get_payment_pages_encodes_provided_filters(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        pages = PaymentPages(client)

        pages.get_payment_pages({"status": "active", "page": 1, "limit": 20, "sort": "desc"})

        client.request.assert_called_once_with(
            "GET",
            "/api/payment-service/external/v1/payment-pages/get-pages?status=active&page=1&limit=20&sort=desc",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize(
        "params,expected_id",
        [
            (7, "7"),
            ("pg_8", "pg_8"),
            ({"pageId": 9}, "9"),
            ({"id": "pg_10"}, "pg_10"),
        ],
    )
    def test_get_page_details_accepts_valid_identifiers(
        self, params: object, expected_id: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        pages = PaymentPages(client)

        pages.get_page_details(params)  # type: ignore[arg-type]

        client.request.assert_called_once_with(
            "GET",
            f"/api/payment-service/external/v1/payment-pages/get-page-details?pageId={expected_id}",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize("bad_id", [None, "", "   ", False, {}])
    def test_get_page_details_rejects_missing_id(self, bad_id: object) -> None:
        client = MagicMock(spec=HttpClient)
        pages = PaymentPages(client)

        with pytest.raises(ValueError, match="pageId"):
            pages.get_page_details(bad_id)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_update_payment_page_sends_put_request(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        pages = PaymentPages(client)

        pages.update_payment_page({"pageId": 12, "pageName": "Updated Page"})

        client.request.assert_called_once_with(
            "PUT",
            "/api/payment-service/external/v1/payment-pages/update-page-details",
            body={"pageId": "12", "pageName": "Updated Page"},
            options=None,
        )

    def test_update_payment_page_requires_page_id(self) -> None:
        client = MagicMock(spec=HttpClient)
        pages = PaymentPages(client)

        with pytest.raises(ValueError, match="pageId"):
            pages.update_payment_page({"pageName": "Missing ID"})

        client.request.assert_not_called()

    def test_update_page_status_sends_put_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        pages = PaymentPages(client)
        payload: UpdatePageStatusPayload = {"pageId": 12, "status": "inactive"}

        pages.update_page_status(payload)

        client.request.assert_called_once_with(
            "PUT",
            "/api/payment-service/external/v1/payment-pages/update-page-status",
            body=payload,
            options=None,
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"pageId": 12},
            {"status": "active"},
            {"pageId": "", "status": "active"},
        ],
    )
    def test_update_page_status_validates_payload(self, bad_payload: dict[str, object]) -> None:
        client = MagicMock(spec=HttpClient)
        pages = PaymentPages(client)

        with pytest.raises(ValueError, match="pageId.*status"):
            pages.update_page_status(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_delete_page_sends_post_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        pages = PaymentPages(client)
        payload: DeletePagePayload = {"pageId": 12, "isDeleted": True}

        pages.delete_page(payload)

        client.request.assert_called_once_with(
            "POST",
            "/api/payment-service/external/v1/payment-pages/delete-page",
            body=payload,
            options=None,
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"pageId": 12},
            {"isDeleted": True},
            {"pageId": 12, "isDeleted": "true"},
        ],
    )
    def test_delete_page_validates_payload(self, bad_payload: dict[str, object]) -> None:
        client = MagicMock(spec=HttpClient)
        pages = PaymentPages(client)

        with pytest.raises(ValueError, match="pageId.*isDeleted"):
            pages.delete_page(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_get_associated_products_with_search_query(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        pages = PaymentPages(client)

        pages.get_associated_products({"pageId": 5, "searchProduct": "hoodie"})

        client.request.assert_called_once_with(
            "GET",
            "/api/payment-service/external/v1/payment-pages/payment-page-get-product?pageId=5&searchProduct=hoodie",
            body=None,
            options=None,
        )

    def test_add_product_to_payment_page_joins_list_ids(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        pages = PaymentPages(client)

        pages.add_product_to_payment_page({"pageId": 5, "productIds": [101, 102, 103]})

        client.request.assert_called_once_with(
            "POST",
            "/api/payment-service/external/v1/payment-pages/payment-page-add-product",
            body={"pageId": 5, "productIds": "101,102,103"},
            options=None,
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"pageId": 5},
            {"productIds": [1, 2]},
            {"pageId": 5, "productIds": []},
        ],
    )
    def test_add_product_to_payment_page_validates_payload(
        self, bad_payload: dict[str, object]
    ) -> None:
        client = MagicMock(spec=HttpClient)
        pages = PaymentPages(client)

        with pytest.raises(ValueError, match="pageId.*productIds"):
            pages.add_product_to_payment_page(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_delete_product_from_payment_page_accepts_id_or_dict(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        pages = PaymentPages(client)

        pages.delete_product_from_payment_page({"paymentPageProductId": 88})

        client.request.assert_called_once_with(
            "POST",
            "/api/payment-service/external/v1/payment-pages/payment-page-delete-product",
            body={"paymentPageProductId": 88},
            options=None,
        )

    def test_initiate_checkout_dynamic_virtual_account_normalizes_fields(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        pages = PaymentPages(client)

        pages.initiate_checkout_dynamic_virtual_account(
            {
                "access_code": "ACC_123",
                "amount": 12500,
                "email": "payer@example.com",
                "page_reference": "PG_REF_9",
            }
        )

        client.request.assert_called_once_with(
            "POST",
            "/api/payment-service/external/v1/payment-pages/initiate-initialize-checkout-dynamic-virtual-account",
            body={
                "accessCode": "ACC_123",
                "amount": 12500,
                "email": "payer@example.com",
                "pageReference": "PG_REF_9",
            },
            options=None,
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"accessCode": "ACC_123"},
            {"amount": 5000},
            {"accessCode": "ACC_123", "amount": "5000"},
            {"accessCode": "ACC_123", "amount": True},
        ],
    )
    def test_initiate_checkout_dynamic_virtual_account_validates_payload(
        self, bad_payload: dict[str, object]
    ) -> None:
        client = MagicMock(spec=HttpClient)
        pages = PaymentPages(client)

        with pytest.raises(ValueError, match="accessCode.*amount"):
            pages.initiate_checkout_dynamic_virtual_account(bad_payload)  # type: ignore[arg-type]

        client.request.assert_not_called()

    def test_list_and_create_transaction_service_payment_pages(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        pages = PaymentPages(client)

        pages.list_payment_pages()
        client.request.assert_called_with(
            "GET",
            "/api/transaction-service/external/v1/payment-pages",
            body=None,
            options=None,
        )

        pages.create_payment_page_transaction_service({"pageName": "TX Page"})
        client.request.assert_called_with(
            "POST",
            "/api/transaction-service/external/v1/payment-pages",
            body={"pageName": "TX Page"},
            options=None,
        )
