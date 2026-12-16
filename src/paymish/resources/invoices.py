from typing import Any, NotRequired, TypedDict
from urllib.parse import quote, urlencode

from ..client import HttpClient


class CreateInvoicePayload(TypedDict):
    customerEmail: str
    amount: int | float
    note: NotRequired[str]
    sendImmediately: NotRequired[bool]


class ListInvoicesParams(TypedDict, total=False):
    status: str
    startDate: str
    endDate: str
    search: str
    page: int
    limit: int


class InvoiceIdentifierObject(TypedDict, total=False):
    invoiceId: int | str
    id: int | str


class InvoiceRecord(TypedDict, total=False):
    id: int | str
    invoiceId: int | str
    customerEmail: str
    amount: int | float
    note: str
    status: str
    sendImmediately: bool


def _resolve_invoice_id(identifier: int | str | InvoiceIdentifierObject) -> str:
    """Extract and validate an invoice identifier for URL path interpolation."""
    if isinstance(identifier, dict):
        raw_id = (
            identifier.get("invoiceId")
            if identifier.get("invoiceId") is not None
            else identifier.get("id")
        )
    else:
        raw_id = identifier

    if raw_id is None or isinstance(raw_id, bool):
        raise ValueError("Invalid parameter: 'invoiceId' is required to retrieve invoice details.")

    str_id = str(raw_id).strip() if isinstance(raw_id, str) else str(raw_id)
    if not str_id:
        raise ValueError("Invalid parameter: 'invoiceId' is required to retrieve invoice details.")

    return str_id


class Invoices:
    """Invoice management endpoints for the Paymish API."""

    _INVOICES_ENDPOINT = "/api/payment-service/external/v1/invoices"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def create_invoice(
        self,
        payload: CreateInvoicePayload,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create an invoice.

        POST /api/payment-service/external/v1/invoices
        """
        if (
            not isinstance(payload, dict)
            or not payload.get("customerEmail")
            or payload.get("amount") is None
            or isinstance(payload.get("amount"), bool)
        ):
            raise ValueError(
                "Invalid payload: 'customerEmail' and 'amount' are required to create an invoice."
            )

        return self._client.request(
            "POST",
            self._INVOICES_ENDPOINT,
            body=payload,
            options=options,
        )

    def list_invoices(
        self,
        params: ListInvoicesParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of invoices with optional filters.

        GET /api/payment-service/external/v1/invoices
        """
        query_pairs: list[tuple[str, str]] = []
        if isinstance(params, dict):
            for key, value in params.items():
                if value is not None:
                    if isinstance(value, bool):
                        query_pairs.append((key, "true" if value else "false"))
                    else:
                        query_pairs.append((key, str(value)))

        endpoint = (
            f"{self._INVOICES_ENDPOINT}?{urlencode(query_pairs)}"
            if query_pairs
            else self._INVOICES_ENDPOINT
        )
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_invoice_by_id(
        self,
        invoice_id: int | str | InvoiceIdentifierObject,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a single invoice by its ID.

        GET /api/payment-service/external/v1/invoices/{id}
        """
        resolved_id = _resolve_invoice_id(invoice_id)
        encoded_id = quote(resolved_id, safe="")
        endpoint = f"{self._INVOICES_ENDPOINT}/{encoded_id}"
        return self._client.request("GET", endpoint, body=None, options=options)
