# Architecture

## Overview

Three layers: `src/search/api.py` for HTTP, `src/search/indexer.py` for
core logic, and `src/search/store.py` for persistence.

## Core layer

The core layer exposes `dispatch()` and `release()`. The default port is 8090.

## Storage layer

`IndexerStore` wraps the pool. See [the setup guide](setup.md) for migrations.
