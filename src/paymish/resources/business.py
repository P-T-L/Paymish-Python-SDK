from typing import Any, NotRequired, TypedDict

from ..client import HttpClient


class ChangeBusinessModePayload(TypedDict):
    isLive: bool


class CreateBusinessPayload(TypedDict):
    countryId: int
    businessName: str
    businessCategory: int
    businessDescription: NotRequired[str]


class BusinessProfile(TypedDict, total=False):
    id: int | str
    businessName: str
    businessDescription: str
    businessCategory: int | str
    countryId: int | str
    isLive: bool


class Business:
    """Business management endpoints for the Paymish API."""

    _CHANGE_MODE_ENDPOINT = "/api/user-service/external/v1/change-business-mode"
    _GET_DETAILS_ENDPOINT = "/api/user-service/external/v1/get-business-detail"
    _CREATE_BUSINESS_ENDPOINT = "/api/user-service/external/v1/add-new-business"
    _LIST_BUSINESSES_ENDPOINT = "/api/user-service/external/v1/business-list"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def change_mode(
        self, payload: ChangeBusinessModePayload | bool, options: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Change the mode (live or not live) of the business.

        POST /api/user-service/external/v1/change-business-mode
        """
        if isinstance(payload, bool):
            is_live = payload
        elif isinstance(payload, dict):
            is_live = payload.get("isLive")
        else:
            is_live = None

        if not isinstance(is_live, bool):
            raise ValueError("Invalid payload: 'isLive' must be a boolean value (True or False).")

        return self._client.request(
            "POST", self._CHANGE_MODE_ENDPOINT, body={"isLive": is_live}, options=options
        )

    def get_details(self, options: dict[str, Any] | None = None) -> dict[str, Any]:
        """Retrieve full details for the authenticated business profile.

        GET /api/user-service/external/v1/get-business-detail
        """
        return self._client.request("GET", self._GET_DETAILS_ENDPOINT, body=None, options=options)

    def create_business(
        self, payload: CreateBusinessPayload, options: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Add a new business profile.

        POST /api/user-service/external/v1/add-new-business
        """
        if (
            not payload
            or payload.get("countryId") is None
            or not payload.get("businessName")
            or payload.get("businessCategory") is None
        ):
            raise ValueError(
                "Invalid payload: 'countryId', 'businessName' and 'businessCategory' are required."
            )

        return self._client.request(
            "POST", self._CREATE_BUSINESS_ENDPOINT, body=payload, options=options
        )

    def list_businesses(self, options: dict[str, Any] | None = None) -> dict[str, Any]:
        """Retrieve the list of businesses associated with the account.

        GET /api/user-service/external/v1/business-list
        """
        return self._client.request(
            "GET", self._LIST_BUSINESSES_ENDPOINT, body=None, options=options
        )
