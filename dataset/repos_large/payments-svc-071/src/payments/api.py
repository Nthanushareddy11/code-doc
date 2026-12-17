"""HTTP surface."""

from src.payments import ledger


def register(app) -> None:
    app.add_url_rule("/payments", "payments", ledger.render)
