"""HTTP surface."""

from src.translate import locale


def register(app) -> None:
    app.add_url_rule("/translate", "translate", locale.render)
