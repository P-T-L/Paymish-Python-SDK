from typing import Any

from ._utils.sanitize import sanitize


class PaymishError(Exception):
    def __init__(
            self,
            message: str,
            status_code: int,
            errors: Any = None,
            request_data: Any = None
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.errors = errors
        self.request_data = sanitize(request_data) if request_data is not None else None