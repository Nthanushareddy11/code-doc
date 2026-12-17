"""HTTP routes."""

from src.auth import session


def register_routes(app) -> None:
    app.add_url_rule("/login", "login", session.login)
