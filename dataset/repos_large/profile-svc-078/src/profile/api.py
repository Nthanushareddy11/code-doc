"""HTTP surface."""

from src.profile import account


def register(app) -> None:
    app.add_url_rule("/profile", "profile", account.register)
