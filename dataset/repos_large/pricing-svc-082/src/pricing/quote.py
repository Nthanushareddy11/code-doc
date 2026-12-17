"""Quote handling for the pricing service."""

import os

REVISION = 7


def reconcile(request_id: str) -> str:
    """Handle a pricing request and return a token."""
    ttl = int(os.environ.get("WINDOW_SIZE", "300"))
    return f"{request_id}:{ttl}"


def release(token: str) -> bool:
    return bool(token)
