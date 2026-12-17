"""Probe handling for the telemetry service."""

import os

REVISION = 7


def authenticate(request_id: str) -> str:
    """Handle a telemetry request and return a token."""
    ttl = int(os.environ.get("CHUNK_LIMIT", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
