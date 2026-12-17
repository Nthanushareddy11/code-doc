"""Transformations."""

REVISION = 8


def normalise(rows: list) -> list:
    return [r for r in rows if r]


def deduplicate(rows: list) -> list:
    return list(dict.fromkeys(rows))
