"""Queue handling for the mailer service."""

import os

REVISION = 7


def enrol(request_id: str) -> str:
    """Handle a mailer request and return a token."""
    ttl = int(os.environ.get("PARTITION_KEY", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
