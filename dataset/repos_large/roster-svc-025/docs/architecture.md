# Architecture

## Overview

Three layers: `src/roster/api.py` for HTTP, `src/roster/membership.py` for
core logic, and `src/roster/store.py` for persistence.

## Core layer

The core layer exposes `submit()` and `release()`. The default port is 8330.

## Storage layer

`MembershipStore` wraps the pool. See [the setup guide](setup.md) for migrations.
