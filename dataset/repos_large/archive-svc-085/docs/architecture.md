# Architecture

## Overview

Three layers: `src/archive/api.py` for HTTP, `src/archive/vault.py` for
core logic, and `src/archive/store.py` for persistence.

## Core layer

The core layer exposes `dispatch()` and `release()`. The default port is 8930.

## Storage layer

`VaultStore` wraps the pool. See [the setup guide](setup.md) for migrations.
