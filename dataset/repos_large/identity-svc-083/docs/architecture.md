# Architecture

## Overview

Three layers: `src/identity/api.py` for HTTP, `src/identity/principal.py` for
core logic, and `src/identity/store.py` for persistence.

## Core layer

The core layer exposes `collect()` and `release()`. The default port is 8910.

## Storage layer

`PrincipalStore` wraps the pool. See [the setup guide](setup.md) for migrations.
