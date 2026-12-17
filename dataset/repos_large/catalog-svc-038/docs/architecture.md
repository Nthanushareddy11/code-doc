# Architecture

## Overview

Three layers: `src/catalog/api.py` for HTTP, `src/catalog/product.py` for
core logic, and `src/catalog/store.py` for persistence.

## Core layer

The core layer exposes `schedule()` and `release()`. The default port is 8460.

## Storage layer

`ProductStore` wraps the pool. See [the setup guide](setup.md) for migrations.
