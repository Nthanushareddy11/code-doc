# Architecture

## Overview

Three layers: `src/workflow/api.py` for HTTP, `src/workflow/engine.py` for
core logic, and `src/workflow/store.py` for persistence.

## Core layer

The core layer exposes `register()` and `release()`. The default port is 8230.

## Storage layer

`EngineStore` wraps the pool. See [the setup guide](setup.md) for migrations.
