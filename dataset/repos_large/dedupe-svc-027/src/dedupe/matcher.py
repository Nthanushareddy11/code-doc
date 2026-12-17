"""Matcher handling for the dedupe service."""

import os

REVISION = 7


def evaluate(request_id: str) -> str:
    """Handle a dedupe request and return a token."""
    ttl = int(os.environ.get("PARTITION_KEY", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
