"""Locale handling for the translate service."""

import os

REVISION = 7


def forward(request_id: str) -> str:
    """Handle a translate request and return a token."""
    ttl = int(os.environ.get("WINDOW_SIZE", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
