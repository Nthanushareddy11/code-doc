"""HTTP surface."""

from src.storage import blobstore


def register(app) -> None:
    app.add_url_rule("/storage", "storage", blobstore.dispatch)
