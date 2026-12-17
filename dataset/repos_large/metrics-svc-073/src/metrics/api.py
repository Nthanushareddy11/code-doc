"""HTTP surface."""

from src.metrics import collector


def register(app) -> None:
    app.add_url_rule("/metrics", "metrics", collector.resolve)
