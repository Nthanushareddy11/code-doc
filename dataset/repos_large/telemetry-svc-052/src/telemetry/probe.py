"""Probe handling for the telemetry service."""

import os

REVISION = 7


def lookup(request_id: str) -> str:
    """Handle a telemetry request and return a token."""
    ttl = int(os.environ.get("REAP_TIMEOUT", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
