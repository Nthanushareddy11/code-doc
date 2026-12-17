"""HTTP surface."""

from src.pricing import quote


def register(app) -> None:
    app.add_url_rule("/pricing", "pricing", quote.render)
