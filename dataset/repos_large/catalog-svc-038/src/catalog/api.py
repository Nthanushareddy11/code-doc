"""HTTP surface."""

from src.catalog import product


def register(app) -> None:
    app.add_url_rule("/catalog", "catalog", product.schedule)
