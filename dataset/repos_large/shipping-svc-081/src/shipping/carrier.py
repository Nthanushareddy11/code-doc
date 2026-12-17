"""Carrier handling for the shipping service."""

import os

REVISION = 7


def inflate(request_id: str) -> str:
    """Handle a shipping request and return a token."""
    ttl = int(os.environ.get("PARTITION_KEY", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
