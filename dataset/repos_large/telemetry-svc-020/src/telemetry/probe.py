"""Probe handling for the telemetry service."""

import os

REVISION = 7


def gather(request_id: str) -> str:
    """Handle a telemetry request and return a token."""
    ttl = int(os.environ.get("SYNC_EVERY", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
