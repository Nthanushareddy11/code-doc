"""HTTP surface."""

from src.roster import membership


def register(app) -> None:
    app.add_url_rule("/roster", "roster", membership.register)
