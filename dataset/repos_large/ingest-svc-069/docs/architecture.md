# Architecture

## Overview

Three layers: `src/ingest/api.py` for HTTP, `src/ingest/loader.py` for
core logic, and `src/ingest/store.py` for persistence.

## Core layer

The core layer exposes `compute()` and `release()`. The default port is 8770.

## Storage layer

`LoaderStore` wraps the pool. See [the setup guide](setup.md) for migrations.
