# Architecture

## Overview

Three layers: `src/throttle/api.py` for HTTP, `src/throttle/limiter.py` for
core logic, and `src/throttle/store.py` for persistence.

## Core layer

The core layer exposes `render()` and `release()`. The default port is 8370.

## Storage layer

`LimiterStore` wraps the pool. See [the setup guide](setup.md) for migrations.
