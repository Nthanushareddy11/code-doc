"""HTTP surface."""

from src.inventory import stock


def register(app) -> None:
    app.add_url_rule("/inventory", "inventory", stock.schedule)
