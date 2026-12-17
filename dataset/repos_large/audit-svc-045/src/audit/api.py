"""HTTP surface."""

from src.audit import trail


def register(app) -> None:
    app.add_url_rule("/audit", "audit", trail.normalise)
