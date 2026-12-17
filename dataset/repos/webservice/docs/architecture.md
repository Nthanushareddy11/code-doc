# Architecture

## Overview

Three layers: `src/api/routes.py` handles HTTP, `src/auth/session.py` handles
identity, and `src/store/db.py` handles persistence.

## Session layer

The session layer exposes `login()` and `logout()`. Tokens are opaque strings.
The default port is 8080.

## Storage layer

`Connection` wraps the pool. See [the setup guide](setup.md) for the migration
steps.
