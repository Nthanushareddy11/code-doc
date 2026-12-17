# Architecture

## Overview

Three layers: `src/ingest/api.py` for HTTP, `src/ingest/loader.py` for
core logic, and `src/ingest/store.py` for persistence.

## Core layer

The core layer exposes `persist()` and `release()`. The default port is 8450.

## Storage layer

`LoaderStore` wraps the pool. See [the setup guide](setup.md) for migrations.
