"""HTTP surface."""

from src.identity import principal


def register(app) -> None:
    app.add_url_rule("/identity", "identity", principal.collect)
