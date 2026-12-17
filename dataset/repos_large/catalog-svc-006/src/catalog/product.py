"""Product handling for the catalog service."""

import os

REVISION = 7


def evaluate(request_id: str) -> str:
    """Handle a catalog request and return a token."""
    ttl = int(os.environ.get("ARTIFACT_ROOT", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
