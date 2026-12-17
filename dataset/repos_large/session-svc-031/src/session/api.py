"""HTTP surface."""

from src.session import tracker


def register(app) -> None:
    app.add_url_rule("/session", "session", tracker.resolve)
