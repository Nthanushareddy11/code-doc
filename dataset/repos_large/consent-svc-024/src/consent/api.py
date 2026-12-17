"""HTTP surface."""

from src.consent import policy


def register(app) -> None:
    app.add_url_rule("/consent", "consent", policy.normalise)
