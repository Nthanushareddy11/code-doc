"""KDD-Bench: a labelled benchmark for organisational knowledge decay.

No public benchmark exists for this task. CoDocBench (Pai et al., MSR 2025)
labels code-documentation alignment at function granularity; bus-factor work
labels nothing at all. Neither provides repository-level ground truth spanning
documentation staleness, code-documentation drift and expertise concentration
together, which is what this system has to be measured against.

This script synthesises repositories with *known* defects and a machine-readable
answer key. Synthetic construction is a deliberate trade: it buys exact labels
and reproducibility at the cost of realism, so the benchmark is used for
precision and recall while real repositories are used for scale, throughput and
manual audit. That two-tier design is stated in the datasheet.

Each repository is generated with real git history at controlled timestamps, so
the freshness and bus-factor signals have genuine temporal structure rather than
being simulated.

Usage:
    python dataset/build_dataset.py                 # writes ./dataset/repos
    python dataset/build_dataset.py --out /tmp/bench --seed 7
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCHEMA_VERSION = "1.0"
NOW = datetime(2026, 8, 1, 12, 0, tzinfo=timezone.utc)

# Defect taxonomy. Every seeded defect carries one of these codes so results can
# be broken down by category rather than reported as a single aggregate.
DEFECT_TYPES = {
    "D1": ("claim_violation", "dependency removed from the manifest but still documented"),
    "D2": ("claim_violation", "dependency major version diverged from the manifest"),
    "D3": ("claim_violation", "function renamed in code, old name still documented"),
    "D4": ("claim_violation", "configuration key renamed, old key still documented"),
    "D5": ("claim_violation", "documented command has no matching Makefile target"),
    "D6": ("reference_rot", "documentation links to a path that does not exist"),
    "D7": ("freshness", "code changed repeatedly after the describing section was written"),
    "D8": ("contradiction", "two sections state incompatible values for the same fact"),
    "D9": ("expertise_risk", "sole author of a file is inactive"),
    "D10": ("expertise_risk", "knowledge concentrated in one active contributor"),
}

AUTHORS = {
    "asha": "Asha Rao <asha@example.com>",
    "ravi": "Ravi Menon <ravi@example.com>",
    "gone": "Dev Gone <dev.gone@example.com>",
    "mira": "Mira Sen <mira@example.com>",
}


def git(root: Path, *args: str, when: datetime | None = None,
        author: str = AUTHORS["asha"]) -> None:
    name, email = author.split(" <")[0], author.split("<")[1].rstrip(">")
    env = dict(os.environ)
    env.update({
        "GIT_AUTHOR_NAME": name, "GIT_AUTHOR_EMAIL": email,
        "GIT_COMMITTER_NAME": name, "GIT_COMMITTER_EMAIL": email,
    })
    if when:
        stamp = when.strftime("%Y-%m-%dT%H:%M:%S%z")
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = stamp
    subprocess.run(["git", *args], cwd=str(root), check=True,
                   capture_output=True, env=env)


class RepoBuilder:
    def __init__(self, root: Path, name: str):
        self.root = root
        self.name = name
        self.positives: list[dict] = []
        self.negatives: list[dict] = []
        if root.exists():
            shutil.rmtree(root)
        root.mkdir(parents=True)
        git(root, "init", "-q", "-b", "main")

    def write(self, rel: str, text: str) -> None:
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text.lstrip("\n"), encoding="utf-8")

    def commit(self, msg: str, days_ago: int, author: str = AUTHORS["asha"]) -> None:
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", msg,
            when=NOW - timedelta(days=days_ago), author=author)

    def defect(self, code: str, subject: str, note: str) -> None:
        signal, description = DEFECT_TYPES[code]
        self.positives.append({
            "defect_id": f"{self.name}-{code}-{len(self.positives) + 1}",
            "type": code, "kind": signal, "category": description,
            "subject": subject, "note": note,
        })

    def clean(self, subject: str, note: str) -> None:
        self.negatives.append({"kind": "any", "subject": subject, "note": note})

    def finish(self) -> dict:
        key = {
            "schema_version": SCHEMA_VERSION,
            "repository": self.name,
            "positives": self.positives,
            "negatives": self.negatives,
        }
        (self.root / "ANSWER_KEY.json").write_text(
            json.dumps(key, indent=2), encoding="utf-8")
        self.commit("answer key", 1)
        return key


# --------------------------------------------------------------------------
# Repository 1: a web service. Dependency and symbol drift dominate.
# --------------------------------------------------------------------------

def build_webservice(out: Path) -> dict:
    b = RepoBuilder(out / "webservice", "webservice")

    b.write("requirements.txt", "flask==3.0.1\nrequests==2.31.0\npyyaml==6.0.1\n")
    b.write("Makefile", "build:\n\tpython -m build\n\ntest:\n\tpytest -q\n")
    b.write(".env.example", "DATABASE_URL=postgres://localhost/app\nCACHE_TTL=300\nLOG_LEVEL=info\n")
    b.write("src/auth/session.py", '''
"""Session handling."""

import os


def login(username: str, password: str) -> str:
    """Authenticate and return a session token."""
    ttl = int(os.environ.get("CACHE_TTL", "300"))
    return f"{username}:{ttl}"


def logout(token: str) -> bool:
    return bool(token)
''')
    b.write("src/store/db.py", '''
"""Database access layer."""

import os


class Connection:
    def __init__(self) -> None:
        self.url = os.environ["DATABASE_URL"]

    def query(self, sql: str) -> list:
        return []
''')
    b.write("src/api/routes.py", '''
"""HTTP routes."""

from src.auth import session


def register_routes(app) -> None:
    app.add_url_rule("/login", "login", session.login)
''')
    b.write("README.md", '''
# Sample Service

## Installation

The service requires flask 3.0 and pyyaml. Run `pip install requests` to add
the HTTP client.

## Configuration

Set `DATABASE_URL` and `CACHE_TTL` before starting. The default port is 8080.

## Usage

Call `login()` from `src/auth/session.py` to obtain a token. Build with
`make build`.
''')
    b.commit("initial service", 400)

    b.write("src/store/db.py", '''
"""Database access layer."""

import os


class Connection:
    def __init__(self) -> None:
        self.url = os.environ["DATABASE_URL"]
        self.pool_size = int(os.environ.get("DB_POOL_SIZE", "5"))

    def query(self, sql: str) -> list:
        return []

    def close(self) -> None:
        pass
''')
    b.commit("add pooling", 330, AUTHORS["ravi"])

    b.write("docs/architecture.md", '''
# Architecture

## Overview

Three layers: `src/api/routes.py` handles HTTP, `src/auth/session.py` handles
identity, and `src/store/db.py` handles persistence.

## Session layer

The session layer exposes `login()` and `logout()`. Tokens are opaque strings.
The default port is 8080.

## Storage layer

`Connection` wraps the pool. See [the setup guide](setup.md) for the migration
steps.
''')
    b.commit("architecture doc", 300)
    b.defect("D6", "docs/architecture.md", "links to docs/setup.md, which never existed")

    for i, day in enumerate([200, 150, 120, 90, 60, 30, 20]):
        b.write("src/auth/session.py", f'''
"""Session handling."""

import os

REVISION = {i + 1}


def authenticate(username: str, password: str) -> str:
    """Authenticate and return a session token."""
    ttl = int(os.environ.get("SESSION_TTL", "300"))
    return f"{{username}}:{{ttl}}"


def logout(token: str) -> bool:
    return bool(token)
''')
        b.commit(f"session revision {i + 1}", day,
                 AUTHORS["asha"] if i % 2 == 0 else AUTHORS["ravi"])

    b.defect("D3", "login", "renamed to authenticate; README and architecture still say login()")
    b.defect("D4", "CACHE_TTL", "replaced by SESSION_TTL in code and in .env.example")
    b.defect("D7", "docs/architecture.md#session-layer",
             "session code changed seven times after the section was written")

    b.write("requirements.txt", "flask==2.2.5\nrequests==2.31.0\n")
    b.write(".env.example",
            "DATABASE_URL=postgres://localhost/app\nSESSION_TTL=300\n"
            "DB_POOL_SIZE=5\nLOG_LEVEL=info\n")
    b.commit("downgrade flask, drop pyyaml", 25)
    b.defect("D2", "flask", "README states flask 3.0, manifest pins 2.2.5")
    b.defect("D1", "pyyaml", "README lists pyyaml, removed from requirements")

    b.write("docs/deploy.md", '''
# Deployment

## Ports

The service runs on port 9090 behind the proxy.

## Commands

Build the image with `make image`.
''')
    b.commit("deploy notes", 15)
    b.defect("D5", "image", "`make image` has no matching Makefile target")

    b.write("src/legacy/importer.py", '''
"""Legacy bulk importer. Unmaintained."""


def import_rows(rows: list) -> int:
    return len(rows)
''')
    b.commit("legacy importer", 350, AUTHORS["gone"])
    b.defect("D9", "src/legacy/importer.py", "sole author inactive for 350 days")

    b.write("docs/storage.md", '''
# Storage

The `Connection` class lives in `src/store/db.py`. Set `DB_POOL_SIZE` to tune
the pool. Run tests with `make test`.
''')
    b.commit("storage doc", 5)
    b.clean("docs/storage.md", "accurate and current; must not be flagged")

    return b.finish()


# --------------------------------------------------------------------------
# Repository 2: a data pipeline. Contradiction and freshness dominate.
# --------------------------------------------------------------------------

def build_pipeline(out: Path) -> dict:
    b = RepoBuilder(out / "pipeline", "pipeline")

    b.write("requirements.txt", "pandas==2.1.0\npyarrow==14.0.0\n")
    b.write("Makefile", "run:\n\tpython -m etl\n\nlint:\n\truff check .\n")
    b.write(".env.example", "WAREHOUSE_URL=snowflake://acct\nBATCH_SIZE=1000\n")
    b.write("etl/extract.py", '''
"""Source extraction."""

import os


def read_batch(source: str) -> list:
    size = int(os.environ.get("BATCH_SIZE", "1000"))
    return [source] * size
''')
    b.write("etl/transform.py", '''
"""Transformations."""


def normalise(rows: list) -> list:
    return [r for r in rows if r]
''')
    b.write("etl/load.py", '''
"""Warehouse loading."""

import os


def write_batch(rows: list) -> int:
    target = os.environ["WAREHOUSE_URL"]
    return len(rows)
''')
    b.write("README.md", '''
# ETL Pipeline

## Setup

Requires pandas 2.1 and pyarrow. Set `WAREHOUSE_URL` and `BATCH_SIZE`.

## Running

Run the pipeline with `make run`. The default batch size is 1000.
''')
    b.commit("initial pipeline", 500, AUTHORS["mira"])

    b.write("docs/tuning.md", '''
# Tuning

## Batching

The default batch size is 5000 for throughput. Increase it only if the
warehouse can absorb the write rate.

## Parallelism

Call `read_batch()` from `etl/extract.py` on each shard.
''')
    b.commit("tuning guide", 420, AUTHORS["mira"])
    b.defect("D8", "batch", "README says the default batch size is 1000, tuning says 5000")

    for i, day in enumerate([380, 300, 240, 180, 120, 70, 40, 15]):
        b.write("etl/transform.py", f'''
"""Transformations."""

REVISION = {i + 1}


def normalise(rows: list) -> list:
    return [r for r in rows if r]


def deduplicate(rows: list) -> list:
    return list(dict.fromkeys(rows))
''')
        b.commit(f"transform revision {i + 1}", day, AUTHORS["mira"])

    b.write("docs/overview.md", '''
# Overview

## Stages

Extraction lives in `etl/extract.py`, transformation in `etl/transform.py`,
loading in `etl/load.py`.

## Reference

See [the schema notes](schema.md).
''')
    b.commit("overview", 350, AUTHORS["mira"])
    b.defect("D6", "docs/overview.md", "links to docs/schema.md, which does not exist")
    b.defect("D7", "docs/overview.md#stages",
             "transform code changed repeatedly after the section was written")
    b.defect("D10", "etl/transform.py", "all knowledge concentrated in one contributor")

    b.write("docs/ops.md", '''
# Operations

Lint the project with `make lint` before opening a pull request.
''')
    b.commit("ops notes", 10, AUTHORS["mira"])
    b.clean("docs/ops.md", "accurate and current; must not be flagged")

    return b.finish()


# --------------------------------------------------------------------------
# Repository 3: a clean control. Contains no seeded defects at all.
# --------------------------------------------------------------------------

def build_control(out: Path) -> dict:
    b = RepoBuilder(out / "control", "control")

    b.write("requirements.txt", "click==8.1.7\n")
    b.write("Makefile", "test:\n\tpytest -q\n")
    b.write(".env.example", "APP_MODE=production\n")
    b.write("app/cli.py", '''
"""Command line entry point."""

import os


def main() -> int:
    mode = os.environ.get("APP_MODE", "production")
    return 0 if mode else 1
''')
    b.write("app/core.py", '''
"""Core logic."""


class Engine:
    def start(self) -> bool:
        return True
''')
    b.write("README.md", '''
# Control Project

## Install

Requires click 8.1. Set `APP_MODE` before running.

## Usage

The entry point is `main()` in `app/cli.py`. The `Engine` class lives in
`app/core.py`. Run tests with `make test`.
''')
    b.commit("initial", 90, AUTHORS["asha"])

    # A second active contributor, so the control repo carries no expertise
    # risk either: knowledge is shared and both authors are recent.
    b.write("app/core.py", '''
"""Core logic."""


class Engine:
    def start(self) -> bool:
        return True

    def stop(self) -> bool:
        return True
''')
    b.commit("add Engine.stop", 60, AUTHORS["ravi"])

    b.write("docs/guide.md", '''
# Guide

## Getting started

Call `main()` to start the application. Configure it through `APP_MODE`.
''')
    # Documentation is re-touched AFTER the last code change, so the control
    # carries no freshness lag either. Without this the control would contain a
    # defect by construction and could not serve as a true-negative baseline.
    b.write("README.md", '''
# Control Project

## Install

Requires click 8.1. Set `APP_MODE` before running.

## Usage

The entry point is `main()` in `app/cli.py`. The `Engine` class lives in
`app/core.py`, which exposes `start()` and `stop()`. Run tests with
`make test`.
''')
    b.commit("guide and README refresh", 20, AUTHORS["ravi"])

    b.clean("README.md", "accurate and current; must not be flagged")
    b.clean("docs/guide.md", "accurate and current; must not be flagged")

    return b.finish()


BUILDERS = {
    "webservice": build_webservice,
    "pipeline": build_pipeline,
    "control": build_control,
}


def build(out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    keys = {name: fn(out) for name, fn in BUILDERS.items()}

    by_type: dict[str, int] = {}
    by_signal: dict[str, int] = {}
    for key in keys.values():
        for d in key["positives"]:
            by_type[d["type"]] = by_type.get(d["type"], 0) + 1
            by_signal[d["kind"]] = by_signal.get(d["kind"], 0) + 1

    manifest = {
        "name": "KDD-Bench",
        "schema_version": SCHEMA_VERSION,
        "generated": datetime.now(timezone.utc).isoformat(),
        "reference_date": NOW.isoformat(),
        "repositories": [
            {
                "name": name,
                "path": f"repos/{name}",
                "positives": len(key["positives"]),
                "negatives": len(key["negatives"]),
            }
            for name, key in keys.items()
        ],
        "totals": {
            "repositories": len(keys),
            "seeded_defects": sum(len(k["positives"]) for k in keys.values()),
            "clean_sections": sum(len(k["negatives"]) for k in keys.values()),
        },
        "defect_types": {
            code: {"signal": sig, "description": desc,
                   "count": by_type.get(code, 0)}
            for code, (sig, desc) in DEFECT_TYPES.items()
        },
        "defects_by_signal": by_signal,
        "answer_keys": {name: key for name, key in keys.items()},
    }
    (out.parent / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build the KDD-Bench dataset")
    ap.add_argument("--out", default=str(Path(__file__).parent / "repos"),
                    help="directory to write the repositories into")
    args = ap.parse_args(argv)

    manifest = build(Path(args.out).resolve())
    t = manifest["totals"]
    print(f"KDD-Bench {manifest['schema_version']}: "
          f"{t['repositories']} repositories, {t['seeded_defects']} seeded defects, "
          f"{t['clean_sections']} clean sections")
    for r in manifest["repositories"]:
        print(f"  {r['name']:<12} {r['positives']} defects, {r['negatives']} clean")
    print(f"\nmanifest: {Path(args.out).parent / 'manifest.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
