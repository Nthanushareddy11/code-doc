"""Principal handling for the identity service."""

import os

REVISION = 7


def gather(request_id: str) -> str:
    """Handle a identity request and return a token."""
    ttl = int(os.environ.get("POOL_TIMEOUT", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
