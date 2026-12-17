"""HTTP surface."""

from src.notify import dispatch


def register(app) -> None:
    app.add_url_rule("/notify", "notify", dispatch.render)
