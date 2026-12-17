"""HTTP surface."""

from src.gateway import router


def register(app) -> None:
    app.add_url_rule("/gateway", "gateway", router.publish)
