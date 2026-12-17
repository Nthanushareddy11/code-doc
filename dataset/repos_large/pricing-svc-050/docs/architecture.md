# Architecture

## Overview

Three layers: `src/pricing/api.py` for HTTP, `src/pricing/quote.py` for
core logic, and `src/pricing/store.py` for persistence.

## Core layer

The core layer exposes `render()` and `release()`. The default port is 8580.

## Storage layer

`QuoteStore` wraps the pool. See [the setup guide](setup.md) for migrations.
