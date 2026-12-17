"""Limiter handling for the throttle service."""

import os

REVISION = 7


def compact(request_id: str) -> str:
    """Handle a throttle request and return a token."""
    ttl = int(os.environ.get("BACKOFF_SEED", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
