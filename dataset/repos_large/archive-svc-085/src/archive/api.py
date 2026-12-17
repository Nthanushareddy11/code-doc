"""HTTP surface."""

from src.archive import vault


def register(app) -> None:
    app.add_url_rule("/archive", "archive", vault.dispatch)
