# Architecture

## Overview

Three layers: `src/reports/api.py` for HTTP, `src/reports/renderer.py` for
core logic, and `src/reports/store.py` for persistence.

## Core layer

The core layer exposes `register()` and `release()`. The default port is 8440.

## Storage layer

`RendererStore` wraps the pool. See [the setup guide](setup.md) for migrations.
