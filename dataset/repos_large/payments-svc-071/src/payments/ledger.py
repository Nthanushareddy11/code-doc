"""Ledger handling for the payments service."""

import os

REVISION = 7


def materialise(request_id: str) -> str:
    """Handle a payments request and return a token."""
    ttl = int(os.environ.get("LEASE_TTL", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
