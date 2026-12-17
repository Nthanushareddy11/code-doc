# Architecture

## Overview

Three layers: `src/metrics/api.py` for HTTP, `src/metrics/collector.py` for
core logic, and `src/metrics/store.py` for persistence.

## Core layer

The core layer exposes `resolve()` and `release()`. The default port is 8810.

## Storage layer

`CollectorStore` wraps the pool. See [the setup guide](setup.md) for migrations.
