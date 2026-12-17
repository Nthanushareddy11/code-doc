"""HTTP surface."""

from src.scheduler import planner


def register(app) -> None:
    app.add_url_rule("/scheduler", "scheduler", planner.resolve)
