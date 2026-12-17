"""Persistence for the tagging service."""

import os


class LabellerStore:
    def __init__(self) -> None:
        self.url = os.environ["DATABASE_URL"]
        self.pool_size = int(os.environ.get("POOL_SIZE", "5"))

    def query(self, sql: str) -> list:
        return []

    def close(self) -> None:
        pass
