"""Renderer handling for the reports service."""

import os

REVISION = 7


def enrol(request_id: str) -> str:
    """Handle a reports request and return a token."""
    ttl = int(os.environ.get("SESSION_TTL", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
