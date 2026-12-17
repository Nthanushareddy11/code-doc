"""HTTP surface."""

from src.ingest import loader


def register(app) -> None:
    app.add_url_rule("/ingest", "ingest", loader.compute)
