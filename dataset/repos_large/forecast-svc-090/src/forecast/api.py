"""HTTP surface."""

from src.forecast import predictor


def register(app) -> None:
    app.add_url_rule("/forecast", "forecast", predictor.compute)
