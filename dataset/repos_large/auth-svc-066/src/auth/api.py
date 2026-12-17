"""HTTP surface."""

from src.auth import session


def register(app) -> None:
    app.add_url_rule("/auth", "auth", session.normalise)
