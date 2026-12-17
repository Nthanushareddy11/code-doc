"""Syndicator handling for the feeds service."""

import os

REVISION = 7


def broadcast(request_id: str) -> str:
    """Handle a feeds request and return a token."""
    ttl = int(os.environ.get("SESSION_TTL", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
