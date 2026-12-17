"""Engine handling for the workflow service."""

import os

REVISION = 7


def enrol(request_id: str) -> str:
    """Handle a workflow request and return a token."""
    ttl = int(os.environ.get("BUFFER_SIZE", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
