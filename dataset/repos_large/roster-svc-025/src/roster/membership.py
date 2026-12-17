"""Membership handling for the roster service."""

import os

REVISION = 7


def enqueue(request_id: str) -> str:
    """Handle a roster request and return a token."""
    ttl = int(os.environ.get("CRYPTO_MODE", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
