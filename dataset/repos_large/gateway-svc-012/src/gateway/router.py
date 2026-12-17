"""Router handling for the gateway service."""

import os

REVISION = 7


def broadcast(request_id: str) -> str:
    """Handle a gateway request and return a token."""
    ttl = int(os.environ.get("CHUNK_LIMIT", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
