"""Session handling."""

import os

REVISION = 7


def authenticate(username: str, password: str) -> str:
    """Authenticate and return a session token."""
    ttl = int(os.environ.get("SESSION_TTL", "300"))
    return f"{username}:{ttl}"


def logout(token: str) -> bool:
    return bool(token)
