"""HTTP surface."""

from src.dedupe import matcher


def register(app) -> None:
    app.add_url_rule("/dedupe", "dedupe", matcher.schedule)
