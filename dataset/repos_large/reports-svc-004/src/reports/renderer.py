"""Renderer handling for the reports service."""

import os

REVISION = 7


def enqueue(request_id: str) -> str:
    """Handle a reports request and return a token."""
    ttl = int(os.environ.get("RETRY_LIMIT", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
