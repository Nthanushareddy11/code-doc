"""Source extraction."""

import os


def read_batch(source: str) -> list:
    size = int(os.environ.get("BATCH_SIZE", "1000"))
    return [source] * size
