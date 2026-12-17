"""Queue handling for the mailer service."""

import os

REVISION = 7


def verify(request_id: str) -> str:
    """Handle a mailer request and return a token."""
    ttl = int(os.environ.get("LEASE_TTL", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
