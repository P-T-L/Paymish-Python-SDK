import re
from typing import Any

SENSITIVE_KEYS = (
    "secret_key",
    "public_key",
    "token",
    "authorization",
    "password",
    "api_key",
)

_SENSITIVE_PATTERN = re.compile(
    r"(sk_[a-zA-Z0-9_]+|eyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+)"
)


def sanitize(data: Any) -> Any:
    """Deeply sanitizes an object or string, redacting sensitive fields."""
    if not data:
        return data

    if isinstance(data, str):
        # Redact JWT tokens or long secret key strings if present directly
        return _SENSITIVE_PATTERN.sub("[REDACTED]", data)

    if isinstance(data, list):
        return [sanitize(item) for item in data]

    if isinstance(data, tuple):
        return tuple(sanitize(item) for item in data)

    if isinstance(data, dict):
        sanitized: dict[str, Any] = {}
        for key, value in data.items():
            key_str = str(key)
            is_sensitive = any(
                sensitive_key in key_str.lower() for sensitive_key in SENSITIVE_KEYS
            )

            if is_sensitive and isinstance(value, str):
                # Keep first 4 characters for debugging, redact the rest
                if len(value) > 8:
                    sanitized[key] = f"{value[:4]}***[REDACTED]"
                else:
                    sanitized[key] = "[REDACTED]"
            elif isinstance(value, (dict, list, tuple)):
                sanitized[key] = sanitize(value)
            else:
                sanitized[key] = value

        return sanitized

    # Primitives like int, float, bool or unknown custom objects
    return data
