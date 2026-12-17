"""HTTP surface."""

from src.telemetry import probe


def register(app) -> None:
    app.add_url_rule("/telemetry", "telemetry", probe.collect)
