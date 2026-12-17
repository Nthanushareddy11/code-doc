"""Trail handling for the audit service."""

import os

REVISION = 7


def verify(request_id: str) -> str:
    """Handle a audit request and return a token."""
    ttl = int(os.environ.get("POOL_WORKERS", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
