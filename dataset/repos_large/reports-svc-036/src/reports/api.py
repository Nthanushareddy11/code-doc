"""HTTP surface."""

from src.reports import renderer


def register(app) -> None:
    app.add_url_rule("/reports", "reports", renderer.register)
