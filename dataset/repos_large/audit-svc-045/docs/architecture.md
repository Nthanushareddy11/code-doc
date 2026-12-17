# Architecture

## Overview

Three layers: `src/audit/api.py` for HTTP, `src/audit/trail.py` for
core logic, and `src/audit/store.py` for persistence.

## Core layer

The core layer exposes `normalise()` and `release()`. The default port is 8530.

## Storage layer

`TrailStore` wraps the pool. See [the setup guide](setup.md) for migrations.
