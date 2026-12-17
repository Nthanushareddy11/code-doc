# Architecture

## Overview

Three layers: `src/inventory/api.py` for HTTP, `src/inventory/stock.py` for
core logic, and `src/inventory/store.py` for persistence.

## Core layer

The core layer exposes `schedule()` and `release()`. The default port is 8880.

## Storage layer

`StockStore` wraps the pool. See [the setup guide](setup.md) for migrations.
