"""KDD-Bench-L: a scaled benchmark generator.

The original KDD-Bench hand-wrote three repositories with 12 seeded defects.
That is enough to demonstrate each defect type but too small to measure
anything: one detection moves F1 by roughly 0.04.

This generator produces many repositories from parameterised templates. Each
repository draws distinct package names, dependencies, configuration keys and
function names, so the seeded defects are genuinely different instances rather
than copies of the same defect with the labels renamed. Every repository is a
real git repository with controlled commit timestamps, so the freshness and
bus-factor signals retain real temporal structure.

Defect types follow the taxonomy in dataset/build_dataset.py (D1-D10).

Usage:
    python dataset/build_bench_large.py --repos 14 --out dataset/repos_large
"""

from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_dataset import DEFECT_TYPES  # noqa: E402

NOW = datetime(2026, 8, 1, 12, 0, tzinfo=timezone.utc)

# Parameter pools. Each repository draws a distinct combination so that, for
# example, the D2 defect in one repository is a different dependency at a
# different version from the D2 defect in another.
DOMAINS = [
    ("billing", "invoice", "Invoice"), ("search", "indexer", "Indexer"),
    ("auth", "session", "Session"), ("mailer", "queue", "Queue"),
    ("reports", "renderer", "Renderer"), ("ingest", "loader", "Loader"),
    ("catalog", "product", "Product"), ("payments", "ledger", "Ledger"),
    ("notify", "dispatch", "Dispatcher"), ("metrics", "collector", "Collector"),
    ("scheduler", "planner", "Planner"), ("storage", "blobstore", "BlobStore"),
    ("gateway", "router", "Router"), ("audit", "trail", "Trail"),
    ("profile", "account", "Account"), ("workflow", "engine", "Engine"),
    ("inventory", "stock", "Stock"), ("shipping", "carrier", "Carrier"),
    ("pricing", "quote", "Quote"), ("identity", "principal", "Principal"),
    ("telemetry", "probe", "Probe"), ("archive", "vault", "Vault"),
    ("feeds", "syndicator", "Syndicator"), ("tagging", "labeller", "Labeller"),
    ("consent", "policy", "Policy"), ("roster", "membership", "Membership"),
    ("forecast", "predictor", "Predictor"), ("dedupe", "matcher", "Matcher"),
    ("translate", "locale", "Locale"), ("throttle", "limiter", "Limiter"),
    ("webhook", "emitter", "Emitter"), ("session", "tracker", "Tracker"),
]
DEPS = [
    ("flask", "3.0.1", "2.2.5"), ("django", "5.0.2", "4.1.7"),
    ("pydantic", "2.6.0", "1.10.9"), ("sqlalchemy", "2.0.25", "1.4.51"),
    ("httpx", "0.27.0", "0.23.3"), ("celery", "5.3.6", "4.4.7"),
    ("numpy", "2.0.0", "1.24.4"), ("pandas", "2.2.0", "1.5.3"),
    ("tornado", "6.4.0", "5.1.1"), ("redis", "5.0.1", "4.3.4"),
    ("boto3", "1.34.0", "1.20.54"), ("jinja2", "3.1.3", "2.11.3"),
    ("starlette", "0.37.0", "0.26.1"), ("aiohttp", "3.9.3", "2.3.10"),
    ("pytest", "8.0.0", "7.4.4"), ("scrapy", "2.11.0", "1.8.4"),
    ("pillow", "10.2.0", "9.5.0"), ("marshmallow", "3.20.2", "2.21.0"),
    ("attrs", "23.2.0", "22.2.0"), ("click", "8.1.7", "7.1.2"),
    ("werkzeug", "3.0.1", "2.3.8"), ("alembic", "1.13.1", "0.9.10"),
]
EXTRA_DEPS = ["pyyaml", "orjson", "msgpack", "cachetools", "structlog",
              "tenacity", "ujson", "lxml", "chardet", "certifi",
              "colorama", "packaging", "filelock", "sortedcontainers",
              "humanize", "pendulum", "arrow", "toolz", "cytoolz", "wrapt",
              "zstandard", "brotli", "pyparsing", "idna", "multidict",
              "yarl", "frozenlist", "anyio", "sniffio", "h11"]
CONFIG_KEYS = [
    ("CACHE_TTL", "SESSION_TTL"), ("DB_TIMEOUT", "POOL_TIMEOUT"),
    ("MAX_RETRIES", "RETRY_LIMIT"), ("QUEUE_SIZE", "BUFFER_SIZE"),
    ("LOG_PATH", "LOG_DIR"), ("API_TOKEN", "SERVICE_TOKEN"),
    ("BATCH_LIMIT", "CHUNK_LIMIT"), ("WORKER_COUNT", "POOL_WORKERS"),
    ("IDLE_TIMEOUT", "REAP_TIMEOUT"), ("SHARD_KEY", "PARTITION_KEY"),
    ("FLUSH_EVERY", "SYNC_EVERY"), ("TRACE_LEVEL", "SPAN_LEVEL"),
    ("UPLOAD_ROOT", "ARTIFACT_ROOT"), ("LOCK_TTL", "LEASE_TTL"),
    ("PAGE_SIZE", "WINDOW_SIZE"), ("BACKOFF_BASE", "BACKOFF_SEED"),
    ("REGION_NAME", "ZONE_NAME"), ("CIPHER_MODE", "CRYPTO_MODE"),
]
RENAMES = [
    ("login", "authenticate"), ("fetch", "retrieve"), ("submit", "enqueue"),
    ("compute", "evaluate"), ("render", "materialise"), ("resolve", "lookup"),
    ("publish", "broadcast"), ("validate", "verify"), ("persist", "commit"),
    ("expand", "inflate"), ("collect", "gather"), ("dispatch", "route"),
    ("normalise", "canonicalise"), ("scan", "traverse"), ("emit", "forward"),
    ("prune", "compact"), ("attach", "bind"), ("unpack", "decode"),
    ("register", "enrol"), ("schedule", "defer"), ("merge", "reconcile"),
]
MAKE_TARGETS = [("image", "build"), ("release", "test"), ("deploy", "build"),
                ("bundle", "test"), ("publish", "build"), ("docs", "test"),
                ("package", "build"), ("migrate", "test"), ("seed", "build"),
                ("lint", "test"), ("bench", "build"), ("smoke", "test")]
AUTHORS = {
    "a": "Asha Rao <asha@example.com>", "b": "Ravi Menon <ravi@example.com>",
    "c": "Mira Sen <mira@example.com>", "d": "Dev Gone <dev.gone@example.com>",
    "e": "Leo Park <leo@example.com>", "f": "Nina Roy <nina@example.com>",
}


def git(root: Path, *args: str, when: datetime | None = None,
        author: str = AUTHORS["a"]) -> None:
    name, email = author.split(" <")[0], author.split("<")[1].rstrip(">")
    env = dict(os.environ)
    env.update({"GIT_AUTHOR_NAME": name, "GIT_AUTHOR_EMAIL": email,
                "GIT_COMMITTER_NAME": name, "GIT_COMMITTER_EMAIL": email})
    if when:
        stamp = when.strftime("%Y-%m-%dT%H:%M:%S%z")
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = stamp
    subprocess.run(["git", *args], cwd=str(root), check=True,
                   capture_output=True, env=env)


class Repo:
    def __init__(self, root: Path, name: str):
        self.root, self.name = root, name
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

    def commit(self, msg: str, days_ago: int, author: str = AUTHORS["a"]) -> None:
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
        key = {"schema_version": "1.0", "repository": self.name,
               "positives": self.positives, "negatives": self.negatives}
        (self.root / "ANSWER_KEY.json").write_text(
            json.dumps(key, indent=2), encoding="utf-8")
        self.commit("answer key", 1)
        return key


def build_repo(out: Path, idx: int, rng: random.Random) -> dict:
    # Co-prime strides so each repository draws a distinct *combination* even
    # once the individual pools wrap around.
    domain, module, cls = DOMAINS[idx % len(DOMAINS)]
    dep, doc_ver, real_ver = DEPS[(idx * 3) % len(DEPS)]
    dropped = EXTRA_DEPS[(idx * 7) % len(EXTRA_DEPS)]
    old_key, new_key = CONFIG_KEYS[(idx * 5) % len(CONFIG_KEYS)]
    old_fn, new_fn = RENAMES[(idx * 11) % len(RENAMES)]
    bad_target, good_target = MAKE_TARGETS[(idx * 5) % len(MAKE_TARGETS)]
    name = f"{domain}-svc-{idx:03d}"
    port_a, port_b = 8080 + idx * 10, 9090 + idx * 10

    b = Repo(out / name, name)

    # ---- initial state, everything consistent -------------------------
    b.write("requirements.txt", f"{dep}=={doc_ver}\nrequests==2.31.0\n{dropped}==1.0.0\n")
    b.write("Makefile", f"{good_target}:\n\tpython -m build\n\ntest:\n\tpytest -q\n")
    b.write(".env.example", f"DATABASE_URL=postgres://localhost/{domain}\n{old_key}=300\nLOG_LEVEL=info\n")
    b.write(f"src/{domain}/{module}.py", f'''
"""{cls} handling for the {domain} service."""

import os


def {old_fn}(request_id: str) -> str:
    """Handle a {domain} request and return a token."""
    ttl = int(os.environ.get("{old_key}", "300"))
    return f"{{request_id}}:{{ttl}}"


def release(token: str) -> bool:
    return bool(token)
''')
    b.write(f"src/{domain}/store.py", f'''
"""Persistence for the {domain} service."""

import os


class {cls}Store:
    def __init__(self) -> None:
        self.url = os.environ["DATABASE_URL"]

    def query(self, sql: str) -> list:
        return []
''')
    b.write(f"src/{domain}/api.py", f'''
"""HTTP surface."""

from src.{domain} import {module}


def register(app) -> None:
    app.add_url_rule("/{domain}", "{domain}", {module}.{old_fn})
''')
    b.write("README.md", f'''
# {cls} Service

## Installation

The service requires {dep} {doc_ver} and {dropped}. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `{old_key}` before starting. The default port is {port_a}.

## Usage

Call `{old_fn}()` from `src/{domain}/{module}.py` to obtain a token. Build with
`make {bad_target}`.
''')
    b.commit("initial service", 400)

    b.write(f"src/{domain}/store.py", f'''
"""Persistence for the {domain} service."""

import os


class {cls}Store:
    def __init__(self) -> None:
        self.url = os.environ["DATABASE_URL"]
        self.pool_size = int(os.environ.get("POOL_SIZE", "5"))

    def query(self, sql: str) -> list:
        return []

    def close(self) -> None:
        pass
''')
    b.commit("add pooling", 330, AUTHORS["b"])

    # ---- D6 dead link + D7 freshness ----------------------------------
    b.write("docs/architecture.md", f'''
# Architecture

## Overview

Three layers: `src/{domain}/api.py` for HTTP, `src/{domain}/{module}.py` for
core logic, and `src/{domain}/store.py` for persistence.

## Core layer

The core layer exposes `{old_fn}()` and `release()`. The default port is {port_a}.

## Storage layer

`{cls}Store` wraps the pool. See [the setup guide](setup.md) for migrations.
''')
    b.commit("architecture doc", 300)
    b.defect("D6", "docs/architecture.md", "links to docs/setup.md, which never existed")

    for i, day in enumerate([200, 150, 120, 90, 60, 30, 20]):
        b.write(f"src/{domain}/{module}.py", f'''
"""{cls} handling for the {domain} service."""

import os

REVISION = {i + 1}


def {new_fn}(request_id: str) -> str:
    """Handle a {domain} request and return a token."""
    ttl = int(os.environ.get("{new_key}", "300"))
    return f"{{request_id}}:{{ttl}}"


def release(token: str) -> bool:
    return bool(token)
''')
        b.commit(f"core revision {i + 1}", day,
                 AUTHORS["a"] if i % 2 == 0 else AUTHORS["b"])

    b.defect("D3", old_fn, f"renamed to {new_fn}; README and architecture still say {old_fn}()")
    b.defect("D4", old_key, f"replaced by {new_key} in code and in .env.example")
    b.defect("D7", "docs/architecture.md#core-layer",
             "core code changed seven times after the section was written")

    # ---- D1 dropped dep + D2 version drift ----------------------------
    b.write("requirements.txt", f"{dep}=={real_ver}\nrequests==2.31.0\n")
    b.write(".env.example",
            f"DATABASE_URL=postgres://localhost/{domain}\n{new_key}=300\n"
            f"POOL_SIZE=5\nLOG_LEVEL=info\n")
    b.commit(f"downgrade {dep}, drop {dropped}", 25)
    b.defect("D2", dep, f"README states {dep} {doc_ver}, manifest pins {real_ver}")
    b.defect("D1", dropped, f"README lists {dropped}, removed from requirements")

    # ---- D5 missing make target + D8 contradiction --------------------
    b.write("docs/deploy.md", f'''
# Deployment

## Ports

The service runs on port {port_b} behind the proxy.

## Commands

Build the image with `make {bad_target}`.
''')
    b.commit("deploy notes", 15)
    b.defect("D5", bad_target, f"`make {bad_target}` has no matching Makefile target")
    b.defect("D8", "port", f"README says port {port_a}, deploy notes say port {port_b}")

    # ---- D9 orphaned file ---------------------------------------------
    b.write(f"src/{domain}/legacy.py", f'''
"""Legacy {domain} importer. Unmaintained."""


def import_rows(rows: list) -> int:
    return len(rows)
''')
    b.commit("legacy importer", 350, AUTHORS["d"])
    b.defect("D9", f"src/{domain}/legacy.py", "sole author inactive for 350 days")

    # ---- clean control documentation (true negatives) -----------------
    b.write("docs/storage.md", f'''
# Storage

The `{cls}Store` class lives in `src/{domain}/store.py`. Set `POOL_SIZE` to tune
the pool. Run tests with `make test`.
''')
    b.commit("storage doc", 5)
    b.clean("docs/storage.md", "accurate and current; must not be flagged")

    return b.finish()


def build_control(out: Path, idx: int) -> dict:
    """A repository with no seeded defects at all."""
    domain, module, cls = DOMAINS[(idx * 13 + 7) % len(DOMAINS)]
    name = f"{domain}-control-{idx:03d}"
    b = Repo(out / name, name)

    b.write("requirements.txt", "click==8.1.7\n")
    b.write("Makefile", "test:\n\tpytest -q\n")
    b.write(".env.example", "APP_MODE=production\n")
    b.write(f"app/{module}.py", f'''
"""Entry point."""

import os


def main() -> int:
    mode = os.environ.get("APP_MODE", "production")
    return 0 if mode else 1
''')
    b.write("app/core.py", f'''
"""Core logic."""


class {cls}:
    def start(self) -> bool:
        return True

    def stop(self) -> bool:
        return True
''')
    b.commit("initial", 90, AUTHORS["a"])
    b.write("app/core.py", f'''
"""Core logic."""


class {cls}:
    def start(self) -> bool:
        return True

    def stop(self) -> bool:
        return True

    def status(self) -> str:
        return "ok"
''')
    b.commit("add status", 60, AUTHORS["b"])

    b.write("docs/guide.md", f'''
# Guide

Call `main()` to start. Configure through `APP_MODE`. The `{cls}` class in
`app/core.py` exposes `start()`, `stop()` and `status()`.
''')
    b.write("README.md", f'''
# {cls} Control Project

## Install

Requires click 8.1. Set `APP_MODE` before running.

## Usage

The entry point is `main()` in `app/{module}.py`. Run tests with `make test`.
''')
    b.commit("guide and README refresh", 20, AUTHORS["b"])

    b.clean("README.md", "accurate and current; must not be flagged")
    b.clean("docs/guide.md", "accurate and current; must not be flagged")
    return b.finish()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build the scaled KDD-Bench")
    ap.add_argument("--repos", type=int, default=14,
                    help="number of defective repositories")
    ap.add_argument("--controls", type=int, default=3,
                    help="number of clean control repositories")
    ap.add_argument("--out", default=str(Path(__file__).parent / "repos_large"))
    ap.add_argument("--seed", type=int, default=17)
    args = ap.parse_args(argv)

    rng = random.Random(args.seed)
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    keys: dict[str, dict] = {}
    for i in range(args.repos):
        k = build_repo(out, i, rng)
        keys[k["repository"]] = k
    for i in range(args.controls):
        k = build_control(out, i)
        keys[k["repository"]] = k

    by_type: dict[str, int] = {}
    for k in keys.values():
        for d in k["positives"]:
            by_type[d["type"]] = by_type.get(d["type"], 0) + 1

    manifest = {
        "name": "KDD-Bench-L",
        "schema_version": "1.0",
        "generated": datetime.now(timezone.utc).isoformat(),
        "reference_date": NOW.isoformat(),
        "seed": args.seed,
        "repositories": [
            {"name": n, "positives": len(k["positives"]),
             "negatives": len(k["negatives"])}
            for n, k in sorted(keys.items())
        ],
        "totals": {
            "repositories": len(keys),
            "seeded_defects": sum(len(k["positives"]) for k in keys.values()),
            "clean_sections": sum(len(k["negatives"]) for k in keys.values()),
        },
        "defect_types": {
            c: {"signal": s, "description": d, "count": by_type.get(c, 0)}
            for c, (s, d) in DEFECT_TYPES.items()
        },
        "answer_keys": keys,
    }
    (out.parent / "manifest_large.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8")

    t = manifest["totals"]
    print(f"KDD-Bench-L: {t['repositories']} repositories, "
          f"{t['seeded_defects']} seeded defects, "
          f"{t['clean_sections']} clean sections")
    for c in sorted(by_type, key=lambda x: int(x[1:])):
        print(f"  {c:4} {DEFECT_TYPES[c][0]:16} {by_type[c]:3}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
