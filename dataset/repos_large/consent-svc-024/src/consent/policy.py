"""Policy handling for the consent service."""

import os

REVISION = 7


def canonicalise(request_id: str) -> str:
    """Handle a consent request and return a token."""
    ttl = int(os.environ.get("ARTIFACT_ROOT", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
