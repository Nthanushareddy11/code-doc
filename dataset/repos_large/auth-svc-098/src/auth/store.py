"""Persistence for the auth service."""

import os


class SessionStore:
    def __init__(self) -> None:
        self.url = os.environ["DATABASE_URL"]
        self.pool_size = int(os.environ.get("POOL_SIZE", "5"))

    def query(self, sql: str) -> list:
        return []

    def close(self) -> None:
        pass
