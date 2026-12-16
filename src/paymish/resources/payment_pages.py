from collections.abc import Mapping
from typing import Any, NotRequired, TypedDict
from urllib.parse import urlencode

from ..client import HttpClient

PaymentPageId = int | str


class CheckCustomLinkExistsPayload(TypedDict):
    customLink: str


class CreatePaymentPagePayload(TypedDict):
    businessId: int
    pageName: str
    image: NotRequired[Any]


class GetPaymentPagesParams(TypedDict, total=False):
    status: str
    searchPageText: str
    startDate: str
    endDate: str
    page: int
    limit: int
    sort: str


class PaymentPageIdObject(TypedDict, total=False):
    pageId: PaymentPageId
    id: PaymentPageId


class GetAssociatedProductsParams(TypedDict, total=False):
    pageId: PaymentPageId
    id: PaymentPageId
    searchProduct: str


class UpdatePaymentPagePayload(TypedDict, total=False):
    pageId: PaymentPageId
    id: PaymentPageId
    pageName: str
    image: Any


class UpdatePageStatusPayload(TypedDict):
    pageId: PaymentPageId
    status: str


class DeletePagePayload(TypedDict):
    pageId: PaymentPageId
    isDeleted: bool


class AddProductToPaymentPagePayload(TypedDict, total=False):
    pageId: PaymentPageId
    id: PaymentPageId
    productIds: str | list[int | str]


class DeleteProductFromPaymentPageObject(TypedDict, total=False):
    paymentPageProductId: PaymentPageId
    id: PaymentPageId


class InitiateCheckoutDvaPayload(TypedDict, total=False):
    accessCode: str
    access_code: str
    amount: int | float
    email: str
    pageReference: str
    page_reference: str
    transferSelectedAt: int


class PaymentPageRecord(TypedDict, total=False):
    id: PaymentPageId
    pageId: PaymentPageId
    businessId: int
    pageName: str
    customLink: str
    status: str
    isDeleted: bool


class PaymentPageProductRecord(TypedDict, total=False):
    id: PaymentPageId
    paymentPageProductId: PaymentPageId
    pageId: PaymentPageId
    productId: PaymentPageId


class CheckoutDvaData(TypedDict, total=False):
    accessCode: str
    amount: int | float
    account_number: str
    account_name: str
    bank_name: str
    pageReference: str


def _is_valid_id(value: Any) -> bool:
    """Return True if value is a non-None, non-bool, non-empty ID."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return True


def _extract_id(
    value: PaymentPageId | Mapping[str, Any],
    *keys: str,
) -> Any:
    """Extract a candidate ID from a primitive or dict using ordered keys."""
    if isinstance(value, dict):
        for key in keys:
            if key in value and value[key] is not None:
                return value[key]
        return None
    return value


def _build_multipart_body(
    payload: Mapping[str, Any],
    file_keys: tuple[str, ...] = ("image",),
) -> dict[str, Any] | dict[str, str]:
    """Build either plain form fields or {'data': ..., 'files': ...} for HttpClient."""
    form_fields: dict[str, str] = {}
    files: dict[str, Any] = {}

    for key, value in payload.items():
        if value is None:
            continue
        if key in file_keys:
            files[key] = value
        elif isinstance(value, (list, tuple)):
            for idx, item in enumerate(value):
                if item is not None:
                    form_fields[f"{key}[{idx}]"] = str(item)
        elif isinstance(value, bool):
            form_fields[key] = "true" if value else "false"
        else:
            form_fields[key] = str(value)

    if files:
        return {"data": form_fields, "files": files}
    return form_fields


class PaymentPages:
    """Payment page endpoints for the Paymish API."""

    _CHECK_CUSTOM_LINK_ENDPOINT = (
        "/api/payment-service/external/v1/payment-pages/custom-link-check-exist"
    )
    _CREATE_PAGE_ENDPOINT = "/api/payment-service/external/v1/payment-pages/create-pages"
    _GET_PAGES_ENDPOINT = "/api/payment-service/external/v1/payment-pages/get-pages"
    _GET_PAGE_DETAILS_ENDPOINT = "/api/payment-service/external/v1/payment-pages/get-page-details"
    _UPDATE_PAGE_DETAILS_ENDPOINT = (
        "/api/payment-service/external/v1/payment-pages/update-page-details"
    )
    _UPDATE_PAGE_STATUS_ENDPOINT = (
        "/api/payment-service/external/v1/payment-pages/update-page-status"
    )
    _DELETE_PAGE_ENDPOINT = "/api/payment-service/external/v1/payment-pages/delete-page"
    _GET_PRODUCTS_ENDPOINT = (
        "/api/payment-service/external/v1/payment-pages/payment-page-get-product"
    )
    _ADD_PRODUCT_ENDPOINT = (
        "/api/payment-service/external/v1/payment-pages/payment-page-add-product"
    )
    _DELETE_PRODUCT_ENDPOINT = (
        "/api/payment-service/external/v1/payment-pages/payment-page-delete-product"
    )
    _INITIATE_DVA_ENDPOINT = "/api/payment-service/external/v1/payment-pages/initiate-initialize-checkout-dynamic-virtual-account"  # noqa: E501
    _TX_SERVICE_PAGES_ENDPOINT = "/api/transaction-service/external/v1/payment-pages"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def check_custom_link_exists(
        self,
        payload: CheckCustomLinkExistsPayload,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Check if a custom payment page link exists.

        POST /api/payment-service/external/v1/payment-pages/custom-link-check-exist
        """
        if not isinstance(payload, dict) or not payload.get("customLink"):
            raise ValueError(
                "Invalid payload: 'customLink' is required to check if a custom link exists."
            )

        return self._client.request(
            "POST",
            self._CHECK_CUSTOM_LINK_ENDPOINT,
            body=payload,
            options=options,
        )

    def create_payment_page(
        self,
        payload: CreatePaymentPagePayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a new payment page.

        POST /api/payment-service/external/v1/payment-pages/create-pages
        """
        if (
            not isinstance(payload, dict)
            or payload.get("businessId") is None
            or isinstance(payload.get("businessId"), bool)
            or not payload.get("pageName")
        ):
            raise ValueError(
                "Invalid payload: 'businessId' and 'pageName' are required to create a "
                "payment page."
            )

        request_body = _build_multipart_body(payload)
        return self._client.request(
            "POST",
            self._CREATE_PAGE_ENDPOINT,
            body=request_body,
            options=options,
        )

    def get_payment_pages(
        self,
        params: GetPaymentPagesParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of payment pages with optional filters.

        GET /api/payment-service/external/v1/payment-pages/get-pages
        """
        allowed_keys = ("status", "searchPageText", "startDate", "endDate", "page", "limit", "sort")
        query_pairs: list[tuple[str, str]] = []

        if isinstance(params, dict):
            for key in allowed_keys:
                value = params.get(key)
                if value is not None:
                    if isinstance(value, bool):
                        query_pairs.append((key, "true" if value else "false"))
                    else:
                        query_pairs.append((key, str(value)))

        endpoint = (
            f"{self._GET_PAGES_ENDPOINT}?{urlencode(query_pairs)}"
            if query_pairs
            else self._GET_PAGES_ENDPOINT
        )
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_page_details(
        self,
        params: PaymentPageId | PaymentPageIdObject,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve details of a specific payment page by its ID.

        GET /api/payment-service/external/v1/payment-pages/get-page-details
        """
        page_id = _extract_id(params, "pageId", "id")
        if not _is_valid_id(page_id):
            raise ValueError(
                "Invalid parameter: 'pageId' is required to retrieve payment page details."
            )

        query_string = urlencode({"pageId": str(page_id)})
        return self._client.request(
            "GET",
            f"{self._GET_PAGE_DETAILS_ENDPOINT}?{query_string}",
            body=None,
            options=options,
        )

    def update_payment_page(
        self,
        payload: UpdatePaymentPagePayload | dict[str, Any],
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update the details of an existing payment page.

        PUT /api/payment-service/external/v1/payment-pages/update-page-details
        """
        if not isinstance(payload, dict):
            raise ValueError(
                "Invalid payload: 'pageId' is required to update payment page details."
            )

        page_id = payload.get("pageId") if "pageId" in payload else payload.get("id")
        if not _is_valid_id(page_id):
            raise ValueError(
                "Invalid payload: 'pageId' is required to update payment page details."
            )

        request_body = _build_multipart_body(payload)
        return self._client.request(
            "PUT",
            self._UPDATE_PAGE_DETAILS_ENDPOINT,
            body=request_body,
            options=options,
        )

    def update_page_status(
        self,
        payload: UpdatePageStatusPayload,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update the status of a specific payment page.

        PUT /api/payment-service/external/v1/payment-pages/update-page-status
        """
        if (
            not isinstance(payload, dict)
            or not _is_valid_id(payload.get("pageId"))
            or not payload.get("status")
        ):
            raise ValueError(
                "Invalid payload: 'pageId' and 'status' are required to update payment page status."
            )

        return self._client.request(
            "PUT",
            self._UPDATE_PAGE_STATUS_ENDPOINT,
            body=payload,
            options=options,
        )

    def delete_page(
        self,
        payload: DeletePagePayload,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Delete (or mark as deleted) a payment page.

        POST /api/payment-service/external/v1/payment-pages/delete-page
        """
        if (
            not isinstance(payload, dict)
            or not _is_valid_id(payload.get("pageId"))
            or not isinstance(payload.get("isDeleted"), bool)
        ):
            raise ValueError(
                "Invalid payload: 'pageId' and 'isDeleted' are required to delete a payment page."
            )

        return self._client.request(
            "POST",
            self._DELETE_PAGE_ENDPOINT,
            body=payload,
            options=options,
        )

    def get_associated_products(
        self,
        params: PaymentPageId | GetAssociatedProductsParams,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve products associated with a payment page.

        GET /api/payment-service/external/v1/payment-pages/payment-page-get-product
        """
        page_id = _extract_id(params, "pageId", "id")
        if not _is_valid_id(page_id):
            raise ValueError(
                "Invalid parameter: 'pageId' is required to retrieve products associated with a "
                "payment page."
            )

        query_pairs: list[tuple[str, str]] = [("pageId", str(page_id))]
        search_product = params.get("searchProduct") if isinstance(params, dict) else None
        if search_product is not None and str(search_product) != "":
            query_pairs.append(("searchProduct", str(search_product)))

        endpoint = f"{self._GET_PRODUCTS_ENDPOINT}?{urlencode(query_pairs)}"
        return self._client.request("GET", endpoint, body=None, options=options)

    def add_product_to_payment_page(
        self,
        payload: AddProductToPaymentPagePayload,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Add products to a payment page.

        POST /api/payment-service/external/v1/payment-pages/payment-page-add-product
        """
        if not isinstance(payload, dict):
            raise ValueError(
                "Invalid payload: 'pageId' and 'productIds' are required to add products to a "
                "payment page."
            )

        page_id = payload.get("pageId") if "pageId" in payload else payload.get("id")
        raw_product_ids = payload.get("productIds")

        if not _is_valid_id(page_id) or raw_product_ids is None or raw_product_ids == "":
            raise ValueError(
                "Invalid payload: 'pageId' and 'productIds' are required to add products to a "
                "payment page."
            )

        if isinstance(raw_product_ids, (list, tuple)):
            if not raw_product_ids:
                raise ValueError(
                    "Invalid payload: 'pageId' and 'productIds' are required to add products to a "
                    "payment page."
                )
            formatted_ids = ",".join(str(item) for item in raw_product_ids)
        else:
            formatted_ids = str(raw_product_ids)

        request_payload = {
            "pageId": page_id,
            "productIds": formatted_ids,
        }
        return self._client.request(
            "POST",
            self._ADD_PRODUCT_ENDPOINT,
            body=request_payload,
            options=options,
        )

    def delete_product_from_payment_page(
        self,
        payload: PaymentPageId | DeleteProductFromPaymentPageObject,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Delete a product from a payment page.

        POST /api/payment-service/external/v1/payment-pages/payment-page-delete-product
        """
        product_page_id = _extract_id(payload, "paymentPageProductId", "id")
        if not _is_valid_id(product_page_id):
            raise ValueError(
                "Invalid payload: 'paymentPageProductId' is required to delete a product from a "
                "payment page."
            )

        return self._client.request(
            "POST",
            self._DELETE_PRODUCT_ENDPOINT,
            body={"paymentPageProductId": product_page_id},
            options=options,
        )

    def initiate_checkout_dynamic_virtual_account(
        self,
        payload: InitiateCheckoutDvaPayload,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Initiate a dynamic virtual account for a payment page checkout session.

        POST /api/payment-service/external/v1/payment-pages/initiate-initialize-checkout-dynamic-virtual-account
        """  # noqa: E501
        if not isinstance(payload, dict):
            raise ValueError(
                "Invalid payload: 'accessCode' and numeric 'amount' are required to initiate a "
                "dynamic virtual account."
            )

        access_code = payload.get("accessCode") or payload.get("access_code")
        amount = payload.get("amount")

        if (
            not access_code
            or not isinstance(access_code, str)
            or amount is None
            or isinstance(amount, bool)
            or not isinstance(amount, (int, float))
        ):
            raise ValueError(
                "Invalid payload: 'accessCode' and numeric 'amount' are required to initiate a "
                "dynamic virtual account."
            )

        request_payload: dict[str, Any] = {
            "accessCode": access_code,
            "amount": amount,
        }

        email = payload.get("email")
        if email:
            request_payload["email"] = email

        page_reference = payload.get("pageReference") or payload.get("page_reference")
        if page_reference:
            request_payload["pageReference"] = page_reference

        transfer_selected_at = payload.get("transferSelectedAt")
        if transfer_selected_at is not None:
            request_payload["transferSelectedAt"] = transfer_selected_at

        return self._client.request(
            "POST",
            self._INITIATE_DVA_ENDPOINT,
            body=request_payload,
            options=options,
        )

    def list_payment_pages(
        self,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a list of payment pages via the transaction service.

        GET /api/transaction-service/external/v1/payment-pages
        """
        return self._client.request(
            "GET",
            self._TX_SERVICE_PAGES_ENDPOINT,
            body=None,
            options=options,
        )

    def create_payment_page_transaction_service(
        self,
        payload: dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a payment page via the transaction service.

        POST /api/transaction-service/external/v1/payment-pages
        """
        body = payload if isinstance(payload, dict) else {}
        return self._client.request(
            "POST",
            self._TX_SERVICE_PAGES_ENDPOINT,
            body=body,
            options=options,
        )
