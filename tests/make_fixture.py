"""Build a synthetic git repository with *labelled* knowledge decay.

Ground truth matters here. Real repositories have no staleness labels, so
precision cannot be measured on them directly. This fixture seeds a known set
of defects with a recorded answer key, which is what the evaluation harness
scores against.

Usage:  python tests/make_fixture.py /tmp/fixture_repo
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

NOW = datetime(2026, 8, 1, 12, 0, tzinfo=timezone.utc)


def _git(root: Path, *args: str, when: datetime | None = None,
         author: str = "Asha Rao <asha@example.com>") -> None:
    env = {
        "GIT_AUTHOR_NAME": author.split(" <")[0],
        "GIT_AUTHOR_EMAIL": author.split("<")[1].rstrip(">"),
        "GIT_COMMITTER_NAME": author.split(" <")[0],
        "GIT_COMMITTER_EMAIL": author.split("<")[1].rstrip(">"),
    }
    if when:
        stamp = when.strftime("%Y-%m-%dT%H:%M:%S%z")
        env["GIT_AUTHOR_DATE"] = stamp
        env["GIT_COMMITTER_DATE"] = stamp
    import os

    full = dict(os.environ)
    full.update(env)
    subprocess.run(["git", *args], cwd=str(root), check=True,
                   capture_output=True, env=full)


def write(root: Path, rel: str, text: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.lstrip("\n"), encoding="utf-8")


def build(target: Path) -> dict:
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    _git(target, "init", "-q", "-b", "main")
    _git(target, "config", "user.email", "asha@example.com")
    _git(target, "config", "user.name", "Asha Rao")

    answer_key: dict[str, list[dict]] = {"positives": [], "negatives": []}

    # ---------------------------------------------------------------- t-400
    t0 = NOW - timedelta(days=400)

    write(target, "requirements.txt", """
flask==3.0.1
requests==2.31.0
pyyaml==6.0.1
""")
    write(target, "Makefile", """
build:
\tpython -m build

test:
\tpytest -q
""")
    write(target, ".env.example", """
DATABASE_URL=postgres://localhost/app
CACHE_TTL=300
LOG_LEVEL=info
""")
    write(target, "src/auth/session.py", """
\"\"\"Session handling.\"\"\"

import os


def login(username: str, password: str) -> str:
    \"\"\"Authenticate and return a session token.\"\"\"
    ttl = int(os.environ.get("CACHE_TTL", "300"))
    return f"{username}:{ttl}"


def logout(token: str) -> bool:
    return bool(token)
""")
    write(target, "src/store/db.py", """
\"\"\"Database access layer.\"\"\"

import os


class Connection:
    def __init__(self) -> None:
        self.url = os.environ["DATABASE_URL"]

    def query(self, sql: str) -> list:
        return []
""")
    write(target, "src/api/routes.py", """
\"\"\"HTTP routes.\"\"\"

from src.auth import session
from src.store import db


def register_routes(app) -> None:
    app.add_url_rule("/login", "login", session.login)
""")
    write(target, "README.md", """
# Sample Service

## Installation

The service requires flask 3.0 and pyyaml. Run `pip install requests` to add
the HTTP client.

## Configuration

Set `DATABASE_URL` and `CACHE_TTL` before starting. The default port is 8080.

## Usage

Call `login()` from `src/auth/session.py` to obtain a token. Build with
`make build`.
""")
    _git(target, "add", "-A")
    _git(target, "commit", "-qm", "initial service", when=t0)

    # ------------------------------------------------- second contributor
    t1 = NOW - timedelta(days=330)
    write(target, "src/store/db.py", """
\"\"\"Database access layer.\"\"\"

import os


class Connection:
    def __init__(self) -> None:
        self.url = os.environ["DATABASE_URL"]
        self.pool_size = int(os.environ.get("DB_POOL_SIZE", "5"))

    def query(self, sql: str) -> list:
        return []

    def close(self) -> None:
        pass
""")
    _git(target, "add", "-A")
    _git(target, "commit", "-qm", "add pooling",
         when=t1, author="Ravi Menon <ravi@example.com>")

    # ------------------------------- docs added, then left behind (t-300)
    t2 = NOW - timedelta(days=300)
    write(target, "docs/architecture.md", """
# Architecture

## Overview

Three layers: `src/api/routes.py` handles HTTP, `src/auth/session.py` handles
identity, and `src/store/db.py` handles persistence.

## Session layer

The session layer exposes `login()` and `logout()`. Tokens are opaque strings.
The default port is 8080.

## Storage layer

`Connection` wraps the pool. See [the setup guide](docs/setup.md) for the
migration steps.
""")
    _git(target, "add", "-A")
    _git(target, "commit", "-qm", "architecture doc", when=t2)

    answer_key["positives"].append({
        "kind": "reference_rot", "subject": "docs/architecture.md",
        "note": "links to docs/setup.md which never exists",
    })

    # --------------------- code churns repeatedly, docs do not (t-200..-20)
    for i, day in enumerate([200, 150, 120, 90, 60, 30, 20]):
        ts = NOW - timedelta(days=day)
        write(target, "src/auth/session.py", f"""
\"\"\"Session handling.\"\"\"

import os

REVISION = {i + 1}


def authenticate(username: str, password: str) -> str:
    \"\"\"Authenticate and return a session token.\"\"\"
    ttl = int(os.environ.get("SESSION_TTL", "300"))
    return f"{{username}}:{{ttl}}"


def logout(token: str) -> bool:
    return bool(token)
""")
        author = "Asha Rao <asha@example.com>" if i % 2 == 0 else "Ravi Menon <ravi@example.com>"
        _git(target, "add", "-A")
        _git(target, "commit", "-qm", f"session revision {i + 1}", when=ts, author=author)

    answer_key["positives"].append({
        "kind": "claim_violation", "subject": "login",
        "note": "renamed to authenticate; README and architecture doc still say login()",
    })
    answer_key["positives"].append({
        "kind": "claim_violation", "subject": "CACHE_TTL",
        "note": "replaced by SESSION_TTL in code and removed from .env.example",
    })
    answer_key["positives"].append({
        "kind": "freshness", "subject": "docs/architecture.md#session-layer",
        "note": "session code changed 7 times after the doc was written",
    })

    # ---------------- dependency drift and env drift, docs untouched (t-25)
    t3 = NOW - timedelta(days=25)
    write(target, "requirements.txt", """
flask==2.2.5
requests==2.31.0
""")
    write(target, ".env.example", """
DATABASE_URL=postgres://localhost/app
SESSION_TTL=300
DB_POOL_SIZE=5
LOG_LEVEL=info
""")
    _git(target, "add", "-A")
    _git(target, "commit", "-qm", "downgrade flask, drop pyyaml", when=t3)

    answer_key["positives"].append({
        "kind": "claim_violation", "subject": "flask",
        "note": "README says flask 3.0, manifest pins 2.2.5",
    })
    answer_key["positives"].append({
        "kind": "claim_violation", "subject": "pyyaml",
        "note": "README lists pyyaml, removed from requirements",
    })

    # ------------------------------- contradiction seeded across doc files
    t4 = NOW - timedelta(days=15)
    write(target, "docs/deploy.md", """
# Deployment

## Ports

The service runs on port 9090 behind the proxy.

## Commands

Build the image with `make image`.
""")
    _git(target, "add", "-A")
    _git(target, "commit", "-qm", "deploy notes", when=t4)

    answer_key["positives"].append({
        "kind": "claim_violation", "subject": "image",
        "note": "make image has no Makefile target",
    })

    # -------------------------- an orphaned file: only inactive author (t-350)
    t5 = NOW - timedelta(days=350)
    write(target, "src/legacy/importer.py", """
\"\"\"Legacy bulk importer. Unmaintained.\"\"\"


def import_rows(rows: list) -> int:
    return len(rows)
""")
    _git(target, "add", "-A")
    _git(target, "commit", "-qm", "legacy importer",
         when=t5, author="Dev Gone <dev.gone@example.com>")

    answer_key["positives"].append({
        "kind": "expertise_risk", "subject": "src/legacy/importer.py",
        "note": "sole author inactive for 350 days",
    })

    # ------------------------------- a correct, fresh doc (true negative)
    t6 = NOW - timedelta(days=5)
    write(target, "docs/storage.md", """
# Storage

The `Connection` class lives in `src/store/db.py`. Set `DB_POOL_SIZE` to tune
the pool. Run tests with `make test`.
""")
    _git(target, "add", "-A")
    _git(target, "commit", "-qm", "storage doc", when=t6)

    answer_key["negatives"].append({
        "kind": "any", "subject": "docs/storage.md",
        "note": "accurate and current; should not be flagged",
    })

    (target / "ANSWER_KEY.json").write_text(
        json.dumps(answer_key, indent=2), encoding="utf-8"
    )
    _git(target, "add", "-A")
    _git(target, "commit", "-qm", "answer key", when=t6)

    return answer_key


if __name__ == "__main__":
    dest = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/fixture_repo")
    key = build(dest)
    print(f"built {dest} with {len(key['positives'])} seeded defects")
