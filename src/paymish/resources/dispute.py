from typing import Any, NotRequired, TypedDict
from urllib.parse import urlencode

from ..client import HttpClient


class CreateDisputePayload(TypedDict):
    transactionRef: str
    disputeReason: str
    disputeDescription: str
    image: NotRequired[Any]


class ListDisputesParams(TypedDict, total=False):
    limit: int
    page: int
    search: str


class DisputeReferenceObject(TypedDict, total=False):
    transactionRef: str
    reference: str


class UpdateDisputePayload(TypedDict):
    tnxRef: str
    reason: str
    status: str


class DisputeRecord(TypedDict, total=False):
    id: int | str
    transactionRef: str
    tnxRef: str
    disputeReason: str
    disputeDescription: str
    reason: str
    status: str


def _resolve_transaction_ref(identifier: str | DisputeReferenceObject) -> str:
    """Extract and validate a non-empty transaction reference string."""
    if isinstance(identifier, dict):
        raw_ref = (
            identifier.get("transactionRef")
            if identifier.get("transactionRef") is not None
            else identifier.get("reference")
        )
    else:
        raw_ref = identifier

    if not isinstance(raw_ref, str) or not raw_ref.strip():
        raise ValueError(
            "Invalid parameter: 'transactionRef' is required to retrieve dispute details."
        )

    return raw_ref.strip()


class Dispute:
    """Dispute management endpoints for the Paymish API."""

    _CREATE_DISPUTE_ENDPOINT = "/api/dispute-service/external/v1/create-dispute"
    _LIST_DISPUTES_ENDPOINT = "/api/dispute-service/external/v1/list"
    _GET_DETAILS_ENDPOINT = "/api/dispute-service/external/v1/dispute-details"
    _UPDATE_DISPUTE_ENDPOINT = "/api/dispute-service/external/v1/update-dispute"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def create_dispute(
        self,
        payload: CreateDisputePayload,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a dispute by uploading a document/evidence.

        POST /api/dispute-service/external/v1/create-dispute
        """
        if (
            not isinstance(payload, dict)
            or not payload.get("transactionRef")
            or not payload.get("disputeReason")
            or not payload.get("disputeDescription")
        ):
            raise ValueError(
                "Invalid payload: 'transactionRef', 'disputeReason', and 'disputeDescription' "
                "are required."
            )

        form_data: dict[str, str] = {
            "transactionRef": str(payload["transactionRef"]),
            "disputeReason": str(payload["disputeReason"]),
            "disputeDescription": str(payload["disputeDescription"]),
        }

        request_body: dict[str, Any]
        image = payload.get("image")
        if image is not None:
            request_body = {
                "data": form_data,
                "files": {"image": image},
            }
        else:
            request_body = form_data

        return self._client.request(
            "POST",
            self._CREATE_DISPUTE_ENDPOINT,
            body=request_body,
            options=options,
        )

    def list_disputes(
        self,
        params: ListDisputesParams | dict[str, Any] | None = None,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of disputes.

        GET /api/dispute-service/external/v1/list
        """
        merged: dict[str, Any] = {"limit": 10, "page": 1}
        if isinstance(params, dict):
            merged.update(params)

        query_pairs: list[tuple[str, str]] = []
        for key, value in merged.items():
            if value is not None:
                if isinstance(value, bool):
                    query_pairs.append((key, "true" if value else "false"))
                else:
                    query_pairs.append((key, str(value)))

        endpoint = f"{self._LIST_DISPUTES_ENDPOINT}?{urlencode(query_pairs)}"
        return self._client.request("GET", endpoint, body=None, options=options)

    def get_dispute_details(
        self,
        transaction_ref: str | DisputeReferenceObject,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Retrieve dispute details by transaction reference.

        GET /api/dispute-service/external/v1/dispute-details
        """
        ref = _resolve_transaction_ref(transaction_ref)
        query_string = urlencode({"transactionRef": ref})
        endpoint = f"{self._GET_DETAILS_ENDPOINT}?{query_string}"
        return self._client.request("GET", endpoint, body=None, options=options)

    def update_dispute(
        self,
        payload: UpdateDisputePayload,
        options: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Update an existing dispute record.

        PUT /api/dispute-service/external/v1/update-dispute
        """
        if (
            not isinstance(payload, dict)
            or not payload.get("tnxRef")
            or not payload.get("reason")
            or not payload.get("status")
        ):
            raise ValueError(
                "Invalid payload: 'tnxRef', 'reason', and 'status' are required to update a "
                "dispute."
            )

        return self._client.request(
            "PUT",
            self._UPDATE_DISPUTE_ENDPOINT,
            body=payload,
            options=options,
        )
