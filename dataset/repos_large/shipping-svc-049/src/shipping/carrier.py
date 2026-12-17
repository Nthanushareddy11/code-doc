"""Carrier handling for the shipping service."""

import os

REVISION = 7


def forward(request_id: str) -> str:
    """Handle a shipping request and return a token."""
    ttl = int(os.environ.get("SPAN_LEVEL", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
