"""Account handling for the profile service."""

import os

REVISION = 7


def verify(request_id: str) -> str:
    """Handle a profile request and return a token."""
    ttl = int(os.environ.get("ZONE_NAME", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
