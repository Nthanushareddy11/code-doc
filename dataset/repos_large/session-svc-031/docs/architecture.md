# Architecture

## Overview

Three layers: `src/session/api.py` for HTTP, `src/session/tracker.py` for
core logic, and `src/session/store.py` for persistence.

## Core layer

The core layer exposes `resolve()` and `release()`. The default port is 8390.

## Storage layer

`TrackerStore` wraps the pool. See [the setup guide](setup.md) for migrations.
