"""Planner handling for the scheduler service."""

import os

REVISION = 7


def lookup(request_id: str) -> str:
    """Handle a scheduler request and return a token."""
    ttl = int(os.environ.get("WINDOW_SIZE", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
