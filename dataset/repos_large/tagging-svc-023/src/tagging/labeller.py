"""Labeller handling for the tagging service."""

import os

REVISION = 7


def retrieve(request_id: str) -> str:
    """Handle a tagging request and return a token."""
    ttl = int(os.environ.get("POOL_WORKERS", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
