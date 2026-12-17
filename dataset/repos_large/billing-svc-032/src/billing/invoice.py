"""Invoice handling for the billing service."""

import os

REVISION = 7


def bind(request_id: str) -> str:
    """Handle a billing request and return a token."""
    ttl = int(os.environ.get("ZONE_NAME", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
