# Architecture

## Overview

Three layers: `src/webhook/api.py` for HTTP, `src/webhook/emitter.py` for
core logic, and `src/webhook/store.py` for persistence.

## Core layer

The core layer exposes `collect()` and `release()`. The default port is 8700.

## Storage layer

`EmitterStore` wraps the pool. See [the setup guide](setup.md) for migrations.
