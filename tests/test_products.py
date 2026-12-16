from io import BytesIO
from typing import Any
from unittest.mock import MagicMock

import pytest

from paymish.client import HttpClient
from paymish.resources.products import Products


class TestProductsResource:
    def test_create_product_sends_filtered_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": {"id": 1}}
        products = Products(client)
        payload: dict[str, Any] = {
            "businessId": 10,
            "productName": "Wireless Keyboard",
            "productDescription": "Compact mechanical keyboard",
            "productPrice": 45000,
            "quantityType": "unit",
            "quantityStock": 25,
            "isPhysical": True,
            "ignoredExtra": "nope",
        }

        result = products.create_product(payload, options={"idempotency_key": "idem_prod_1"})

        assert result["status"] == "success"
        client.request.assert_called_once_with(
            "POST",
            "/api/payment-service/external/v1/products/create-product",
            body={
                "businessId": 10,
                "productName": "Wireless Keyboard",
                "productDescription": "Compact mechanical keyboard",
                "productPrice": 45000,
                "quantityType": "unit",
                "quantityStock": 25,
                "isPhysical": True,
            },
            options={"idempotency_key": "idem_prod_1"},
        )

    @pytest.mark.parametrize(
        "bad_payload",
        [
            {},
            {"businessId": 10, "productName": "Item"},
            {
                "businessId": 10,
                "productName": "Item",
                "productDescription": "Desc",
                "productPrice": 100,
                "quantityType": "unit",
                "quantityStock": 5,
                "isPhysical": "yes",
            },
        ],
    )
    def test_create_product_validates_required_fields(self, bad_payload: dict[str, Any]) -> None:
        client = MagicMock(spec=HttpClient)
        products = Products(client)

        with pytest.raises(ValueError, match="businessId.*isPhysical"):
            products.create_product(bad_payload)

        client.request.assert_not_called()

    def test_get_products_omits_query_when_empty(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        products = Products(client)

        products.get_products()

        client.request.assert_called_once_with(
            "GET",
            "/api/payment-service/external/v1/products/get-products",
            body=None,
            options=None,
        )

    def test_get_products_encodes_non_empty_filters(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success", "data": []}
        products = Products(client)

        products.get_products({"status": True, "page": 2, "limit": 10, "startDate": ""})

        client.request.assert_called_once_with(
            "GET",
            "/api/payment-service/external/v1/products/get-products?status=true&page=2&limit=10",
            body=None,
            options=None,
        )

    @pytest.mark.parametrize(
        "identifier,expected_id",
        [
            (12, "12"),
            ("prd_34", "prd_34"),
            ({"productId": 56}, "56"),
            ({"id": "prd_78"}, "prd_78"),
        ],
    )
    def test_get_product_details_and_sub_resources_accept_identifier(
        self, identifier: Any, expected_id: str
    ) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        products = Products(client)

        products.get_product_details(identifier)
        client.request.assert_called_with(
            "GET",
            f"/api/payment-service/external/v1/products/get-product-details?productId={expected_id}",
            body=None,
            options=None,
        )

        products.get_product_media(identifier)
        client.request.assert_called_with(
            "GET",
            f"/api/payment-service/external/v1/products/get-product-media?productId={expected_id}",
            body=None,
            options=None,
        )

        products.get_product_inventory_details(identifier)
        client.request.assert_called_with(
            "GET",
            f"/api/payment-service/external/v1/products/get-product-inventory-details?productId={expected_id}",
            body=None,
            options=None,
        )

        products.get_digital_download_files(identifier)
        client.request.assert_called_with(
            "GET",
            f"/api/payment-service/external/v1/products/get-digital-download-files?productId={expected_id}",
            body=None,
            options=None,
        )

        products.get_delivery_fees(identifier)
        client.request.assert_called_with(
            "GET",
            f"/api/payment-service/external/v1/products/get-delivery-fees?productId={expected_id}",
            body=None,
            options=None,
        )

    def test_delete_and_archive_product_require_product_id_and_bool_status(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        products = Products(client)

        products.delete_product({"productId": 9, "status": True})
        client.request.assert_called_with(
            "POST",
            "/api/payment-service/external/v1/products/delete-product",
            body={"productId": 9, "status": True},
            options=None,
        )

        products.archive_product({"productId": 9, "status": False})
        client.request.assert_called_with(
            "POST",
            "/api/payment-service/external/v1/products/archive-product",
            body={"productId": 9, "status": False},
            options=None,
        )

        with pytest.raises(ValueError, match="productId.*status"):
            products.delete_product({"productId": 9, "status": "true"})

        with pytest.raises(ValueError, match="productId.*status"):
            products.archive_product({"status": True})

    def test_update_product_details_sends_put_payload(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        products = Products(client)
        payload = {
            "productId": 9,
            "productName": "Updated Keyboard",
            "productDescription": "Updated description",
            "productPrice": 50000,
            "quantityType": "unit",
            "quantityStock": 40,
            "minOrder": 1,
            "maxOrder": 10,
            "lowStockAlert": True,
            "notifyStock": 5,
            "shareableUrl": "https://paymish.example/p/keyboard",
            "productBackgroundColor": "#ffffff",
            "deliveryAddress": "Lagos, NG",
            "deliveryNote": "Ships within 24h",
            "redirectAfterPaymentLink": "https://paymish.example/thanks",
            "successMessage": "Payment received",
            "sendNotification": "email",
            "isActive": True,
        }

        products.update_product_details(payload)

        client.request.assert_called_once_with(
            "PUT",
            "/api/payment-service/external/v1/products/update-product-details",
            body=payload,
            options=None,
        )

    def test_upload_media_and_digital_files_send_multipart(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        products = Products(client)
        stream = BytesIO(b"media-bytes")

        products.product_upload_media({"productId": 4, "media": stream})
        client.request.assert_called_with(
            "POST",
            "/api/payment-service/external/v1/products/product-upload-media",
            body={"data": {"productId": "4"}, "files": {"media": stream}},
            options=None,
        )

        products.add_digital_download_files({"productId": 4, "media": stream})
        client.request.assert_called_with(
            "POST",
            "/api/payment-service/external/v1/products/add-digital-download-files",
            body={"data": {"productId": "4"}, "files": {"media": stream}},
            options=None,
        )

    def test_digital_download_mutations_and_expiry(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        products = Products(client)

        products.rename_digital_download_files(
            {"productId": 4, "digitalDownloadFileId": 88, "fileName": "manual_v2.pdf"}
        )
        client.request.assert_called_with(
            "PUT",
            "/api/payment-service/external/v1/products/rename-digital-download-files",
            body={"productId": 4, "digitalDownloadFileId": 88, "fileName": "manual_v2.pdf"},
            options=None,
        )

        products.delete_digital_download_files(
            {"productId": 4, "digitalDownloadFileId": 88, "status": True}
        )
        client.request.assert_called_with(
            "POST",
            "/api/payment-service/external/v1/products/delete-digital-download-files",
            body={"productId": 4, "digitalDownloadFileId": 88, "status": True},
            options=None,
        )

        products.set_download_link_expiry(
            {
                "productId": 4,
                "isDownloadLinkExpiry": True,
                "downloadLinkExpiryDuration": "7d",
            }
        )
        client.request.assert_called_with(
            "PUT",
            "/api/payment-service/external/v1/products/set-download-link-expiry",
            body={
                "productId": 4,
                "isDownloadLinkExpiry": True,
                "downloadLinkExpiryDuration": "7d",
            },
            options=None,
        )

    def test_delivery_fees_crud_and_slug_check(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        products = Products(client)

        products.add_delivery_fees({"productId": 4, "location": "Ikeja", "fees": 1500})
        client.request.assert_called_with(
            "POST",
            "/api/payment-service/external/v1/products/add-delivery-fees",
            body={"productId": 4, "location": "Ikeja", "fees": 1500},
            options=None,
        )

        products.update_delivery_fees(
            {"productId": 4, "deliveryFeesId": 20, "location": "Lekki", "fees": 2500}
        )
        client.request.assert_called_with(
            "PUT",
            "/api/payment-service/external/v1/products/update-delivery-fees",
            body={"productId": 4, "deliveryFeesId": 20, "location": "Lekki", "fees": 2500},
            options=None,
        )

        products.delete_delivery_fees({"productId": 4, "deliveryFeesId": 20, "status": True})
        client.request.assert_called_with(
            "POST",
            "/api/payment-service/external/v1/products/delete-delivery-fees",
            body={"productId": 4, "deliveryFeesId": 20, "status": True},
            options=None,
        )

        products.slug_exist({"slug": "wireless-keyboard"})
        client.request.assert_called_with(
            "POST",
            "/api/payment-service/external/v1/products/slugExist",
            body={"slug": "wireless-keyboard"},
            options=None,
        )

    def test_discount_code_endpoints(self) -> None:
        client = MagicMock(spec=HttpClient)
        client.request.return_value = {"status": "success"}
        products = Products(client)

        products.add_discount_code(
            {
                "productId": 4,
                "code": "SAVE15",
                "value": 15,
                "discounttype": "percentage",
                "isActive": True,
            }
        )
        client.request.assert_called_with(
            "POST",
            "/api/payment-service/external/v1/products/add-discount-code",
            body={
                "productId": 4,
                "code": "SAVE15",
                "value": 15,
                "discounttype": "percentage",
                "isActive": True,
            },
            options=None,
        )

        products.get_discount_codes({"productId": 4, "code": "SAVE15"})
        client.request.assert_called_with(
            "GET",
            "/api/payment-service/external/v1/products/get-discount-codes?productId=4&code=SAVE15",
            body=None,
            options=None,
        )

        products.update_discount_code_details({"discountCodeId": 3, "value": 20})
        client.request.assert_called_with(
            "PUT",
            "/api/payment-service/external/v1/products/update-discount-code-details",
            body={"discountCodeId": 3, "value": 20},
            options=None,
        )

        products.verify_discount_code({"productId": 4, "code": "SAVE15"})
        client.request.assert_called_with(
            "POST",
            "/api/payment-service/external/v1/products/verify-discount-code?productId=4",
            body={"code": "SAVE15"},
            options=None,
        )
