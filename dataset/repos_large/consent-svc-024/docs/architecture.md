# Architecture

## Overview

Three layers: `src/consent/api.py` for HTTP, `src/consent/policy.py` for
core logic, and `src/consent/store.py` for persistence.

## Core layer

The core layer exposes `normalise()` and `release()`. The default port is 8320.

## Storage layer

`PolicyStore` wraps the pool. See [the setup guide](setup.md) for migrations.
