# Architecture

## Overview

Three layers: `src/profile/api.py` for HTTP, `src/profile/account.py` for
core logic, and `src/profile/store.py` for persistence.

## Core layer

The core layer exposes `register()` and `release()`. The default port is 8860.

## Storage layer

`AccountStore` wraps the pool. See [the setup guide](setup.md) for migrations.
