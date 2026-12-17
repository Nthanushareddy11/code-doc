"""Engine handling for the workflow service."""

import os

REVISION = 7


def traverse(request_id: str) -> str:
    """Handle a workflow request and return a token."""
    ttl = int(os.environ.get("POOL_TIMEOUT", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
