"""HTTP surface."""

from src.workflow import engine


def register(app) -> None:
    app.add_url_rule("/workflow", "workflow", engine.register)
