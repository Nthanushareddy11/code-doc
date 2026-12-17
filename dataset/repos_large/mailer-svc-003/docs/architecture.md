# Architecture

## Overview

Three layers: `src/mailer/api.py` for HTTP, `src/mailer/queue.py` for
core logic, and `src/mailer/store.py` for persistence.

## Core layer

The core layer exposes `normalise()` and `release()`. The default port is 8110.

## Storage layer

`QueueStore` wraps the pool. See [the setup guide](setup.md) for migrations.
