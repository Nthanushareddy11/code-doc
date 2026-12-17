"""Command line entry point."""

import os


def main() -> int:
    mode = os.environ.get("APP_MODE", "production")
    return 0 if mode else 1
