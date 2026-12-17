"""Warehouse loading."""

import os


def write_batch(rows: list) -> int:
    target = os.environ["WAREHOUSE_URL"]
    return len(rows)
