"""HTTP surface."""

from src.throttle import limiter


def register(app) -> None:
    app.add_url_rule("/throttle", "throttle", limiter.render)
