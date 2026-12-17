# Architecture

## Overview

Three layers: `src/auth/api.py` for HTTP, `src/auth/session.py` for
core logic, and `src/auth/store.py` for persistence.

## Core layer

The core layer exposes `validate()` and `release()`. The default port is 9060.

## Storage layer

`SessionStore` wraps the pool. See [the setup guide](setup.md) for migrations.
