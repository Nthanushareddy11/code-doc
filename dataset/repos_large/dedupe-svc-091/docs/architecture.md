# Architecture

## Overview

Three layers: `src/dedupe/api.py` for HTTP, `src/dedupe/matcher.py` for
core logic, and `src/dedupe/store.py` for persistence.

## Core layer

The core layer exposes `emit()` and `release()`. The default port is 8990.

## Storage layer

`MatcherStore` wraps the pool. See [the setup guide](setup.md) for migrations.
