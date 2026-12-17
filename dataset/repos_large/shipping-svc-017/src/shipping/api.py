"""HTTP surface."""

from src.shipping import carrier


def register(app) -> None:
    app.add_url_rule("/shipping", "shipping", carrier.schedule)
