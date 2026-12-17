"""Collector handling for the metrics service."""

import os

REVISION = 7


def lookup(request_id: str) -> str:
    """Handle a metrics request and return a token."""
    ttl = int(os.environ.get("SERVICE_TOKEN", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
