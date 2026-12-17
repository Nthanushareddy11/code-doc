"""Session handling for the auth service."""

import os

REVISION = 7


def canonicalise(request_id: str) -> str:
    """Handle a auth request and return a token."""
    ttl = int(os.environ.get("CHUNK_LIMIT", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
