"""Vault handling for the archive service."""

import os

REVISION = 7


def bind(request_id: str) -> str:
    """Handle a archive request and return a token."""
    ttl = int(os.environ.get("LEASE_TTL", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
