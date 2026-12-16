from collections.abc import Mapping
from typing import Any, NotRequired, TypedDict, TypeGuard
from urllib.parse import urlencode

from ..client import HttpClient

ProductId = str | int
ProductComparisonOperator = str


class ProductIdentifierObject(TypedDict, total=False):
    productId: ProductId
    id: ProductId


class CreateProductPayload(TypedDict):
    businessId: ProductId
    productName: str
    productDescription: str
    productPrice: str | int | float
    quantityType: str
    quantityStock: int
    isPhysical: bool


class GetProductsParams(TypedDict, total=False):
    status: bool | str
    quantityType: str
    quantityStock: int
    quantityStockType: ProductComparisonOperator
    productPrice: str | int | float
    productPriceType: ProductComparisonOperator
    searchPlanText: str
    startDate: str
    endDate: str
    limit: int
    page: int


class ProductStatusActionPayload(TypedDict):
    productId: ProductId
    status: bool


class UpdateProductDetailsPayload(TypedDict):
    productId: ProductId
    productName: str
    productDescription: str
    productPrice: str | int | float
    quantityType: str
    quantityStock: int
    minOrder: int
    maxOrder: int
    lowStockAlert: bool
    notifyStock: int
    shareableUrl: str
    productBackgroundColor: str
    deliveryAddress: str
    deliveryNote: str
    redirectAfterPaymentLink: str
    successMessage: str
    sendNotification: str
    isActive: bool


class ProductFileUploadPayload(TypedDict):
    productId: ProductId
    media: Any


class DeleteProductMediaPayload(TypedDict):
    mediaId: ProductId
    status: bool


class RenameDigitalDownloadFilePayload(TypedDict):
    productId: ProductId
    digitalDownloadFileId: ProductId
    fileName: str


class DeleteDigitalDownloadFilePayload(TypedDict):
    productId: ProductId
    digitalDownloadFileId: ProductId
    status: bool


class SetDownloadLinkExpiryPayload(TypedDict):
    productId: ProductId
    isDownloadLinkExpiry: bool
    downloadLinkExpiryDuration: str


class AddDeliveryFeesPayload(TypedDict):
    productId: ProductId
    location: str
    fees: str | int | float


class UpdateDeliveryFeesPayload(TypedDict):
    productId: ProductId
    deliveryFeesId: ProductId
    location: str
    fees: str | int | float


class DeleteDeliveryFeesPayload(TypedDict):
    productId: ProductId
    deliveryFeesId: ProductId
    status: bool


class SlugCheckObject(TypedDict, total=False):
    slug: str


class AddDiscountCodePayload(TypedDict):
    code: str
    value: int | float
    discounttype: str
    productId: NotRequired[ProductId]
    minOrderAmount: NotRequired[int | float]
    maxUsePerCustomer: NotRequired[int]
    maxClaims: NotRequired[int]
    startDate: NotRequired[str]
    endDate: NotRequired[str]
    isActive: NotRequired[bool]
    isDelete: NotRequired[bool]


class GetDiscountCodesParams(TypedDict, total=False):
    productId: ProductId
    code: str


class UpdateDiscountCodeDetailsPayload(TypedDict, total=False):
    discountCodeId: ProductId
    code: str
    value: int | float
    discounttype: str


class VerifyDiscountCodePayload(TypedDict, total=False):
    productId: ProductId
    code: str


class ProductRecord(TypedDict, total=False):
    id: ProductId
    productId: ProductId
    businessId: ProductId
    productName: str
    productDescription: str
    productPrice: str | int | float
    quantityType: str
    quantityStock: int
    isPhysical: bool
    isActive: bool


class ProductMediaRecord(TypedDict, total=False):
    id: ProductId
    mediaId: ProductId
    productId: ProductId
    url: str
    fileName: str
    status: bool


class ProductInventoryRecord(TypedDict, total=False):
    productId: ProductId
    quantityType: str
    quantityStock: int
    minOrder: int
    maxOrder: int
    lowStockAlert: bool
    notifyStock: int


class DeliveryFeeRecord(TypedDict, total=False):
    id: ProductId
    deliveryFeesId: ProductId
    productId: ProductId
    location: str
    fees: str | int | float
    status: bool


class DiscountCodeRecord(TypedDict, total=False):
    id: ProductId
    productId: ProductId
    code: str
    value: int | float
    discounttype: str
    isActive: bool
    isDelete: bool


def _is_present_id(value: Any) -> TypeGuard[ProductId]:
    """Return True if value is a non-None, non-bool, non-blank identifier."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, (int, float))


def _is_valid_number(value: Any) -> bool:
    """Return True if value is an int or float (excluding bool)."""
    return not isinstance(value, bool) and isinstance(value, (int, float))


def _is_valid_price_or_fee(value: Any) -> bool:
    """Return True if value is a non-blank string or valid int/float (excluding bool)."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, (int, float))


def _resolve_product_id(
    identifier: ProductId | ProductIdentifierObject,
    error_message: str,
) -> ProductId:
    """Extract and validate a product ID from a primitive or identifier mapping."""
    if isinstance(identifier, Mapping):
        raw_id = (
            identifier.get("productId")
            if identifier.get("productId") is not None
            else identifier.get("id")
        )
    else:
        raw_id = identifier

    if not _is_present_id(raw_id):
        raise ValueError(error_message)

    return raw_id


def _encode_query(params: Mapping[str, Any] | None) -> str:
    """Serialize non-None, non-empty query parameters."""
    if not isinstance(params, Mapping) or not params:
        return ""

    query_pairs: list[tuple[str, str]] = []
    for key, value in params.items():
        if value is None or value == "":
            continue
        if isinstance(value, bool):
            query_pairs.append((key, "true" if value else "false"))
        else:
            query_pairs.append((key, str(value)))

    return urlencode(query_pairs)


class Products:
    """Product, inventory, media, delivery fee, and discount code endpoints."""

    _CREATE_PRODUCT_ENDPOINT = "/api/payment-service/external/v1/products/create-product"
    _GET_PRODUCTS_ENDPOINT = "/api/payment-service/external/v1/products/get-products"
    _GET_PRODUCT_DETAILS_ENDPOINT = "/api/payment-service/external/v1/products/get-product-details"
    _DELETE_PRODUCT_ENDPOINT = "/api/payment-service/external/v1/products/delete-product"
    _ARCHIVE_PRODUCT_ENDPOINT = "/api/payment-service/external/v1/products/archive-product"
    _UPDATE_PRODUCT_DETAILS_ENDPOINT = (
        "/api/payment-service/external/v1/products/update-product-details"
    )
    _UPLOAD_MEDIA_ENDPOINT = "/api/payment-service/external/v1/products/product-upload-media"
    _GET_MEDIA_ENDPOINT = "/api/payment-service/external/v1/products/get-product-media"
    _DELETE_MEDIA_ENDPOINT = "/api/payment-service/external/v1/products/delete-product-media"
    _GET_INVENTORY_ENDPOINT = (
        "/api/payment-service/external/v1/products/get-product-inventory-details"
    )
    _ADD_DIGITAL_FILES_ENDPOINT = (
        "/api/payment-service/external/v1/products/add-digital-download-files"
    )
    _GET_DIGITAL_FILES_ENDPOINT = (
        "/api/payment-service/external/v1/products/get-digital-download-files"
    )
    _RENAME_DIGITAL_FILES_ENDPOINT = (
        "/api/payment-service/external/v1/products/rename-digital-download-files"
    )
    _DELETE_DIGITAL_FILES_ENDPOINT = (
        "/api/payment-service/external/v1/products/delete-digital-download-files"
    )
    _SET_DOWNLOAD_EXPIRY_ENDPOINT = (
        "/api/payment-service/external/v1/products/set-download-link-expiry"
    )
    _ADD_DELIVERY_FEES_ENDPOINT = "/api/payment-service/external/v1/products/add-delivery-fees"
    _GET_DELIVERY_FEES_ENDPOINT = "/api/payment-service/external/v1/products/get-delivery-fees"
    _UPDATE_DELIVERY_FEES_ENDPOINT = (
        "/api/payment-service/external/v1/products/update-delivery-fees"
    )
    _DELETE_DELIVERY_FEES_ENDPOINT = (
        "/api/payment-service/external/v1/products/delete-delivery-fees"
    )
    _SLUG_EXIST_ENDPOINT = "/api/payment-service/external/v1/products/slugExist"
    _ADD_DISCOUNT_CODE_ENDPOINT = "/api/payment-service/external/v1/products/add-discount-code"
    _GET_DISCOUNT_CODES_ENDPOINT = "/api/payment-service/external/v1/products/get-discount-codes"
    _UPDATE_DISCOUNT_CODE_ENDPOINT = (
        "/api/payment-service/external/v1/products/update-discount-code-details"
    )
    _VERIFY_DISCOUNT_CODE_ENDPOINT = (
        "/api/payment-service/external/v1/products/verify-discount-code"
    )

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def _get_by_product_id(
        self,
        endpoint: str,
        identifier: ProductId | ProductIdentifierObject,
        error_message: str,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Shared helper for GET product sub-resource endpoints keyed by productId."""
        product_id = _resolve_product_id(identifier, error_message)
        query_string = urlencode({"productId": str(product_id)})
        return self._client.request("GET", f"{endpoint}?{query_string}", body=None, options=options)

    def _post_file_upload(
        self,
        endpoint: str,
        payload: ProductFileUploadPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Shared helper for multipart file upload endpoints expecting productId and media."""
        if not isinstance(payload, dict):
            raise ValueError("Invalid payload: 'productId' and 'media' are required.")

        product_id = payload.get("productId")
        media = payload.get("media")
        if not _is_present_id(product_id) or media is None:
            raise ValueError("Invalid payload: 'productId' and 'media' are required.")

        body = {
            "data": {"productId": str(product_id)},
            "files": {"media": media},
        }
        return self._client.request("POST", endpoint, body=body, options=options)

    def create_product(
        self,
        payload: CreateProductPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a new product.

        POST /api/payment-service/external/v1/products/create-product
        """
        if (
            not isinstance(payload, dict)
            or not _is_present_id(payload.get("businessId"))
            or not payload.get("productName")
            or not payload.get("productDescription")
            or not _is_valid_price_or_fee(payload.get("productPrice"))
            or not payload.get("quantityType")
            or not _is_valid_number(payload.get("quantityStock"))
            or not isinstance(payload.get("isPhysical"), bool)
        ):
            raise ValueError(
                "Invalid payload: 'businessId', 'productName', 'productDescription', "
                "'productPrice', 'quantityType', 'quantityStock', and 'isPhysical' are required."
            )

        request_payload: dict[str, Any] = {
            "businessId": payload["businessId"],
            "productName": payload["productName"],
            "productDescription": payload["productDescription"],
            "productPrice": payload["productPrice"],
            "quantityType": payload["quantityType"],
            "quantityStock": payload["quantityStock"],
            "isPhysical": payload["isPhysical"],
        }
        return self._client.request(
            "POST",
            self._CREATE_PRODUCT_ENDPOINT,
            body=request_payload,
            options=options,
        )

    def get_products(
        self,
        params: GetProductsParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of products with optional filters.

        GET /api/payment-service/external/v1/products/get-products
        """
        query_string = _encode_query(params)
        endpoint = (
            f"{self._GET_PRODUCTS_ENDPOINT}?{query_string}"
            if query_string
            else self._GET_PRODUCTS_ENDPOINT
        )
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_product_details(
        self,
        identifier: ProductId | ProductIdentifierObject,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve detailed information for a specific product.

        GET /api/payment-service/external/v1/products/get-product-details
        """
        return self._get_by_product_id(
            self._GET_PRODUCT_DETAILS_ENDPOINT,
            identifier,
            "Invalid parameter: 'productId' is required to retrieve product details.",
            options=options,
        )

    def delete_product(
        self,
        payload: ProductStatusActionPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Delete or update the status of an existing product.

        POST /api/payment-service/external/v1/products/delete-product
        """
        if (
            not isinstance(payload, dict)
            or not _is_present_id(payload.get("productId"))
            or not isinstance(payload.get("status"), bool)
        ):
            raise ValueError("Invalid payload: 'productId' and 'status' are required.")

        return self._client.request(
            "POST",
            self._DELETE_PRODUCT_ENDPOINT,
            body={
                "productId": payload["productId"],
                "status": payload["status"],
            },
            options=options,
        )

    def archive_product(
        self,
        payload: ProductStatusActionPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Archive or unarchive an existing product.

        POST /api/payment-service/external/v1/products/archive-product
        """
        if (
            not isinstance(payload, dict)
            or not _is_present_id(payload.get("productId"))
            or not isinstance(payload.get("status"), bool)
        ):
            raise ValueError("Invalid payload: 'productId' and 'status' are required.")

        return self._client.request(
            "POST",
            self._ARCHIVE_PRODUCT_ENDPOINT,
            body={
                "productId": payload["productId"],
                "status": payload["status"],
            },
            options=options,
        )

    def update_product_details(
        self,
        payload: UpdateProductDetailsPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update detailed information for an existing product.

        PUT /api/payment-service/external/v1/products/update-product-details
        """
        if (
            not isinstance(payload, dict)
            or not _is_present_id(payload.get("productId"))
            or not payload.get("productName")
            or not payload.get("productDescription")
            or not _is_valid_price_or_fee(payload.get("productPrice"))
            or not payload.get("quantityType")
            or not _is_valid_number(payload.get("quantityStock"))
            or not _is_valid_number(payload.get("minOrder"))
            or not _is_valid_number(payload.get("maxOrder"))
            or not isinstance(payload.get("lowStockAlert"), bool)
            or not _is_valid_number(payload.get("notifyStock"))
            or not payload.get("shareableUrl")
            or not payload.get("productBackgroundColor")
            or not payload.get("deliveryAddress")
            or not payload.get("deliveryNote")
            or not payload.get("redirectAfterPaymentLink")
            or not payload.get("successMessage")
            or not payload.get("sendNotification")
            or not isinstance(payload.get("isActive"), bool)
        ):
            raise ValueError(
                "Invalid payload: 'productId', 'productName', 'productDescription', "
                "'productPrice', 'quantityType', 'quantityStock', 'minOrder', 'maxOrder', "
                "'lowStockAlert', 'notifyStock', 'shareableUrl', 'productBackgroundColor', "
                "'deliveryAddress', 'deliveryNote', 'redirectAfterPaymentLink', 'successMessage', "
                "'sendNotification', and 'isActive' are required."
            )

        request_payload: dict[str, Any] = {
            "productId": payload["productId"],
            "productName": payload["productName"],
            "productDescription": payload["productDescription"],
            "productPrice": payload["productPrice"],
            "quantityType": payload["quantityType"],
            "quantityStock": payload["quantityStock"],
            "minOrder": payload["minOrder"],
            "maxOrder": payload["maxOrder"],
            "lowStockAlert": payload["lowStockAlert"],
            "notifyStock": payload["notifyStock"],
            "shareableUrl": payload["shareableUrl"],
            "productBackgroundColor": payload["productBackgroundColor"],
            "deliveryAddress": payload["deliveryAddress"],
            "deliveryNote": payload["deliveryNote"],
            "redirectAfterPaymentLink": payload["redirectAfterPaymentLink"],
            "successMessage": payload["successMessage"],
            "sendNotification": payload["sendNotification"],
            "isActive": payload["isActive"],
        }
        return self._client.request(
            "PUT",
            self._UPDATE_PRODUCT_DETAILS_ENDPOINT,
            body=request_payload,
            options=options,
        )

    def product_upload_media(
        self,
        payload: ProductFileUploadPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Upload a media file for a product using multipart/form-data.

        POST /api/payment-service/external/v1/products/product-upload-media
        """
        return self._post_file_upload(self._UPLOAD_MEDIA_ENDPOINT, payload, options=options)

    def get_product_media(
        self,
        identifier: ProductId | ProductIdentifierObject,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve media associated with a specific product.

        GET /api/payment-service/external/v1/products/get-product-media
        """
        return self._get_by_product_id(
            self._GET_MEDIA_ENDPOINT,
            identifier,
            "Invalid parameter: 'productId' is required to retrieve product media.",
            options=options,
        )

    def delete_product_media(
        self,
        payload: DeleteProductMediaPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Delete or update the status of an existing product media item.

        POST /api/payment-service/external/v1/products/delete-product-media
        """
        if (
            not isinstance(payload, dict)
            or not _is_present_id(payload.get("mediaId"))
            or not isinstance(payload.get("status"), bool)
        ):
            raise ValueError("Invalid payload: 'mediaId' and 'status' are required.")

        return self._client.request(
            "POST",
            self._DELETE_MEDIA_ENDPOINT,
            body={
                "mediaId": payload["mediaId"],
                "status": payload["status"],
            },
            options=options,
        )

    def get_product_inventory_details(
        self,
        identifier: ProductId | ProductIdentifierObject,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve inventory details for a specific product.

        GET /api/payment-service/external/v1/products/get-product-inventory-details
        """
        return self._get_by_product_id(
            self._GET_INVENTORY_ENDPOINT,
            identifier,
            "Invalid parameter: 'productId' is required to retrieve product inventory details.",
            options=options,
        )

    def add_digital_download_files(
        self,
        payload: ProductFileUploadPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Upload a file for digital download associated with a product using multipart/form-data.

        POST /api/payment-service/external/v1/products/add-digital-download-files
        """
        return self._post_file_upload(self._ADD_DIGITAL_FILES_ENDPOINT, payload, options=options)

    def get_digital_download_files(
        self,
        identifier: ProductId | ProductIdentifierObject,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve digital download files associated with a specific product.

        GET /api/payment-service/external/v1/products/get-digital-download-files
        """
        return self._get_by_product_id(
            self._GET_DIGITAL_FILES_ENDPOINT,
            identifier,
            "Invalid parameter: 'productId' is required to retrieve digital download files.",
            options=options,
        )

    def rename_digital_download_files(
        self,
        payload: RenameDigitalDownloadFilePayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Rename an existing digital download file associated with a product.

        PUT /api/payment-service/external/v1/products/rename-digital-download-files
        """
        if (
            not isinstance(payload, dict)
            or not _is_present_id(payload.get("productId"))
            or not _is_present_id(payload.get("digitalDownloadFileId"))
            or not payload.get("fileName")
        ):
            raise ValueError(
                "Invalid payload: 'productId', 'digitalDownloadFileId', and 'fileName' "
                "are required."
            )

        return self._client.request(
            "PUT",
            self._RENAME_DIGITAL_FILES_ENDPOINT,
            body={
                "productId": payload["productId"],
                "digitalDownloadFileId": payload["digitalDownloadFileId"],
                "fileName": payload["fileName"],
            },
            options=options,
        )

    def delete_digital_download_files(
        self,
        payload: DeleteDigitalDownloadFilePayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Delete or update the status of an existing digital download file.

        POST /api/payment-service/external/v1/products/delete-digital-download-files
        """
        if (
            not isinstance(payload, dict)
            or not _is_present_id(payload.get("productId"))
            or not _is_present_id(payload.get("digitalDownloadFileId"))
            or not isinstance(payload.get("status"), bool)
        ):
            raise ValueError(
                "Invalid payload: 'productId', 'digitalDownloadFileId', and 'status' are required."
            )

        return self._client.request(
            "POST",
            self._DELETE_DIGITAL_FILES_ENDPOINT,
            body={
                "productId": payload["productId"],
                "digitalDownloadFileId": payload["digitalDownloadFileId"],
                "status": payload["status"],
            },
            options=options,
        )

    def set_download_link_expiry(
        self,
        payload: SetDownloadLinkExpiryPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Set the download link expiry configuration for a product.

        PUT /api/payment-service/external/v1/products/set-download-link-expiry
        """
        if (
            not isinstance(payload, dict)
            or not _is_present_id(payload.get("productId"))
            or not isinstance(payload.get("isDownloadLinkExpiry"), bool)
            or not payload.get("downloadLinkExpiryDuration")
        ):
            raise ValueError(
                "Invalid payload: 'productId', 'isDownloadLinkExpiry', and "
                "'downloadLinkExpiryDuration' are required."
            )

        return self._client.request(
            "PUT",
            self._SET_DOWNLOAD_EXPIRY_ENDPOINT,
            body={
                "productId": payload["productId"],
                "isDownloadLinkExpiry": payload["isDownloadLinkExpiry"],
                "downloadLinkExpiryDuration": payload["downloadLinkExpiryDuration"],
            },
            options=options,
        )

    def add_delivery_fees(
        self,
        payload: AddDeliveryFeesPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Add delivery fees for a specific location to a product.

        POST /api/payment-service/external/v1/products/add-delivery-fees
        """
        if (
            not isinstance(payload, dict)
            or not _is_present_id(payload.get("productId"))
            or not payload.get("location")
            or not _is_valid_price_or_fee(payload.get("fees"))
        ):
            raise ValueError("Invalid payload: 'productId', 'location', and 'fees' are required.")

        return self._client.request(
            "POST",
            self._ADD_DELIVERY_FEES_ENDPOINT,
            body={
                "productId": payload["productId"],
                "location": payload["location"],
                "fees": payload["fees"],
            },
            options=options,
        )

    def get_delivery_fees(
        self,
        identifier: ProductId | ProductIdentifierObject,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve delivery fees for a specific product.

        GET /api/payment-service/external/v1/products/get-delivery-fees
        """
        return self._get_by_product_id(
            self._GET_DELIVERY_FEES_ENDPOINT,
            identifier,
            "Invalid parameter: 'productId' is required to retrieve delivery fees.",
            options=options,
        )

    def update_delivery_fees(
        self,
        payload: UpdateDeliveryFeesPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update an existing delivery fee record for a product.

        PUT /api/payment-service/external/v1/products/update-delivery-fees
        """
        if (
            not isinstance(payload, dict)
            or not _is_present_id(payload.get("productId"))
            or not _is_present_id(payload.get("deliveryFeesId"))
            or not payload.get("location")
            or not _is_valid_price_or_fee(payload.get("fees"))
        ):
            raise ValueError(
                "Invalid payload: 'productId', 'deliveryFeesId', 'location', and 'fees' "
                "are required."
            )

        return self._client.request(
            "PUT",
            self._UPDATE_DELIVERY_FEES_ENDPOINT,
            body={
                "productId": payload["productId"],
                "deliveryFeesId": payload["deliveryFeesId"],
                "location": payload["location"],
                "fees": payload["fees"],
            },
            options=options,
        )

    def delete_delivery_fees(
        self,
        payload: DeleteDeliveryFeesPayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Delete or update the status of an existing delivery fee record.

        POST /api/payment-service/external/v1/products/delete-delivery-fees
        """
        if (
            not isinstance(payload, dict)
            or not _is_present_id(payload.get("productId"))
            or not _is_present_id(payload.get("deliveryFeesId"))
            or not isinstance(payload.get("status"), bool)
        ):
            raise ValueError(
                "Invalid payload: 'productId', 'deliveryFeesId', and 'status' are required."
            )

        return self._client.request(
            "POST",
            self._DELETE_DELIVERY_FEES_ENDPOINT,
            body={
                "productId": payload["productId"],
                "deliveryFeesId": payload["deliveryFeesId"],
                "status": payload["status"],
            },
            options=options,
        )

    def slug_exist(
        self,
        payload: str | SlugCheckObject | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Check whether a product slug already exists.

        POST /api/payment-service/external/v1/products/slugExist
        """
        if isinstance(payload, Mapping):
            raw_slug = payload.get("slug")
        else:
            raw_slug = payload

        if not isinstance(raw_slug, str) or not raw_slug.strip():
            raise ValueError("Invalid payload: 'slug' is required.")

        return self._client.request(
            "POST",
            self._SLUG_EXIST_ENDPOINT,
            body={"slug": raw_slug},
            options=options,
        )

    def add_discount_code(
        self,
        payload: AddDiscountCodePayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a new discount code.

        POST /api/payment-service/external/v1/products/add-discount-code
        """
        if (
            not isinstance(payload, dict)
            or not payload.get("code")
            or not _is_valid_number(payload.get("value"))
            or not payload.get("discounttype")
        ):
            raise ValueError("Invalid payload: 'code', 'value', and 'discounttype' are required.")

        request_payload: dict[str, Any] = {
            "code": payload["code"],
            "value": payload["value"],
            "discounttype": payload["discounttype"],
        }

        optional_keys = (
            "productId",
            "minOrderAmount",
            "maxUsePerCustomer",
            "maxClaims",
            "startDate",
            "endDate",
            "isActive",
            "isDelete",
        )
        for key in optional_keys:
            val = payload.get(key)
            if val is not None:
                request_payload[key] = val

        return self._client.request(
            "POST",
            self._ADD_DISCOUNT_CODE_ENDPOINT,
            body=request_payload,
            options=options,
        )

    def get_discount_codes(
        self,
        params: GetDiscountCodesParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve discount codes based on optional query parameters like productId or code.

        GET /api/payment-service/external/v1/products/get-discount-codes
        """
        query_pairs: list[tuple[str, str]] = []
        if isinstance(params, Mapping):
            product_id = params.get("productId")
            if _is_present_id(product_id):
                query_pairs.append(("productId", str(product_id)))
            code = params.get("code")
            if code is not None and str(code) != "":
                query_pairs.append(("code", str(code)))

        endpoint = (
            f"{self._GET_DISCOUNT_CODES_ENDPOINT}?{urlencode(query_pairs)}"
            if query_pairs
            else self._GET_DISCOUNT_CODES_ENDPOINT
        )
        return self._client.request("GET", endpoint, body=None, options=options)

    def update_discount_code_details(
        self,
        payload: UpdateDiscountCodeDetailsPayload | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update discount code details.

        PUT /api/payment-service/external/v1/products/update-discount-code-details
        """
        body = dict(payload) if isinstance(payload, Mapping) else {}
        return self._client.request(
            "PUT",
            self._UPDATE_DISCOUNT_CODE_ENDPOINT,
            body=body,
            options=options,
        )

    def verify_discount_code(
        self,
        payload: VerifyDiscountCodePayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Verify a discount code, with an optional product ID query parameter.

        POST /api/payment-service/external/v1/products/verify-discount-code
        """
        if not isinstance(payload, dict) or not payload.get("code"):
            raise ValueError("Invalid payload: 'code' is required.")

        query_pairs: list[tuple[str, str]] = []
        product_id = payload.get("productId")
        if _is_present_id(product_id):
            query_pairs.append(("productId", str(product_id)))

        endpoint = (
            f"{self._VERIFY_DISCOUNT_CODE_ENDPOINT}?{urlencode(query_pairs)}"
            if query_pairs
            else self._VERIFY_DISCOUNT_CODE_ENDPOINT
        )
        return self._client.request(
            "POST",
            endpoint,
            body={"code": payload.get("code")},
            options=options,
        )
