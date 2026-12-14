from typing import Any, NotRequired, TypedDict

from ..client import HttpClient


class AuthCredentials(TypedDict):
    public_key: str
    secret_key: str


class GenerateTokenData(TypedDict, total=False):
    token: str
    access_token: str
    expires_in: int
    token_type: str


class ApiResponse(TypedDict):
    status: str
    message: NotRequired[str]
    data: NotRequired[Any]
    errors: NotRequired[Any]


class Auth:
    """Authentication endpoints for the Paymish API."""

    _GENERATE_TOKEN_ENDPOINT = "/api/user-service/external/v1/generate-token"

    def __init__(self, client: HttpClient) -> None:
        self._client = client

    def generate_token(
        self, credentials: AuthCredentials, options: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Generate an authentication token using public and secret keys.

        POST /api/user-service/external/v1/generate-token
        """
        if (
            not credentials
            or not credentials.get("public_key")
            or not credentials.get("secret_key")
        ):
            raise ValueError("Both public_key and secret_key are required to generate a token.")

        payload: AuthCredentials = {
            "public_key": credentials["public_key"],
            "secret_key": credentials["secret_key"],
        }
        return self._client.request(
            "POST", self._GENERATE_TOKEN_ENDPOINT, body=payload, options=options
        )
