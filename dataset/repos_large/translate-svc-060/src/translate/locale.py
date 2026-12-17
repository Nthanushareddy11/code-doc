"""Locale handling for the translate service."""

import os

REVISION = 7


def inflate(request_id: str) -> str:
    """Handle a translate request and return a token."""
    ttl = int(os.environ.get("ARTIFACT_ROOT", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
