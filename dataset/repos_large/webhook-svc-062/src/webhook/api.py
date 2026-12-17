"""HTTP surface."""

from src.webhook import emitter


def register(app) -> None:
    app.add_url_rule("/webhook", "webhook", emitter.collect)
