"""HTTP surface."""

from src.feeds import syndicator


def register(app) -> None:
    app.add_url_rule("/feeds", "feeds", syndicator.dispatch)
