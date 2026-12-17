# Architecture

## Overview

Three layers: `src/payments/api.py` for HTTP, `src/payments/ledger.py` for
core logic, and `src/payments/store.py` for persistence.

## Core layer

The core layer exposes `render()` and `release()`. The default port is 8790.

## Storage layer

`LedgerStore` wraps the pool. See [the setup guide](setup.md) for migrations.
