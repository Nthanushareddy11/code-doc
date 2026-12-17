"""BlobStore handling for the storage service."""

import os

REVISION = 7


def broadcast(request_id: str) -> str:
    """Handle a storage request and return a token."""
    ttl = int(os.environ.get("BACKOFF_SEED", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
