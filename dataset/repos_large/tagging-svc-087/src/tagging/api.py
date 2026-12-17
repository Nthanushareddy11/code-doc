"""HTTP surface."""

from src.tagging import labeller


def register(app) -> None:
    app.add_url_rule("/tagging", "tagging", labeller.normalise)
