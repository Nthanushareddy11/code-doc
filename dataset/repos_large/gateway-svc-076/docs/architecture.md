# Architecture

## Overview

Three layers: `src/gateway/api.py` for HTTP, `src/gateway/router.py` for
core logic, and `src/gateway/store.py` for persistence.

## Core layer

The core layer exposes `unpack()` and `release()`. The default port is 8840.

## Storage layer

`RouterStore` wraps the pool. See [the setup guide](setup.md) for migrations.
