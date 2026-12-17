"""Trail handling for the audit service."""

import os

REVISION = 7


def canonicalise(request_id: str) -> str:
    """Handle a audit request and return a token."""
    ttl = int(os.environ.get("PARTITION_KEY", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
