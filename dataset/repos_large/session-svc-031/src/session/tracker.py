"""Tracker handling for the session service."""

import os

REVISION = 7


def lookup(request_id: str) -> str:
    """Handle a session request and return a token."""
    ttl = int(os.environ.get("SPAN_LEVEL", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
