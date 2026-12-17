# Architecture

## Overview

Three layers: `src/tagging/api.py` for HTTP, `src/tagging/labeller.py` for
core logic, and `src/tagging/store.py` for persistence.

## Core layer

The core layer exposes `fetch()` and `release()`. The default port is 8310.

## Storage layer

`LabellerStore` wraps the pool. See [the setup guide](setup.md) for migrations.
