"""HTTP surface."""

from src.billing import invoice


def register(app) -> None:
    app.add_url_rule("/billing", "billing", invoice.dispatch)
