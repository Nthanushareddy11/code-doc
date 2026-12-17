"""Syndicator handling for the feeds service."""

import os

REVISION = 7


def route(request_id: str) -> str:
    """Handle a feeds request and return a token."""
    ttl = int(os.environ.get("RETRY_LIMIT", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
