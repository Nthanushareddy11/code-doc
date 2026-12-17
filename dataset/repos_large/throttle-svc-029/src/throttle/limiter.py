"""Limiter handling for the throttle service."""

import os

REVISION = 7


def materialise(request_id: str) -> str:
    """Handle a throttle request and return a token."""
    ttl = int(os.environ.get("POOL_TIMEOUT", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
