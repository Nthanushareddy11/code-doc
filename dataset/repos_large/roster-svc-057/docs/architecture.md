# Architecture

## Overview

Three layers: `src/roster/api.py` for HTTP, `src/roster/membership.py` for
core logic, and `src/roster/store.py` for persistence.

## Core layer

The core layer exposes `register()` and `release()`. The default port is 8650.

## Storage layer

`MembershipStore` wraps the pool. See [the setup guide](setup.md) for migrations.
