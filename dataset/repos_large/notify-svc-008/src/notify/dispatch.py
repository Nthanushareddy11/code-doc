"""Dispatcher handling for the notify service."""

import os

REVISION = 7


def materialise(request_id: str) -> str:
    """Handle a notify request and return a token."""
    ttl = int(os.environ.get("LOG_DIR", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
