"""HTTP surface."""

from src.search import indexer


def register(app) -> None:
    app.add_url_rule("/search", "search", indexer.dispatch)
