"""HTTP surface."""

from src.mailer import queue


def register(app) -> None:
    app.add_url_rule("/mailer", "mailer", queue.normalise)
