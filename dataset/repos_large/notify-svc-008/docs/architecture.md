# Architecture

## Overview

Three layers: `src/notify/api.py` for HTTP, `src/notify/dispatch.py` for
core logic, and `src/notify/store.py` for persistence.

## Core layer

The core layer exposes `render()` and `release()`. The default port is 8160.

## Storage layer

`DispatcherStore` wraps the pool. See [the setup guide](setup.md) for migrations.
