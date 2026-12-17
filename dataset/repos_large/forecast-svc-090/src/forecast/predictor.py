"""Predictor handling for the forecast service."""

import os

REVISION = 7


def evaluate(request_id: str) -> str:
    """Handle a forecast request and return a token."""
    ttl = int(os.environ.get("SESSION_TTL", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
