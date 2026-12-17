# Architecture

## Overview

Three layers: `src/shipping/api.py` for HTTP, `src/shipping/carrier.py` for
core logic, and `src/shipping/store.py` for persistence.

## Core layer

The core layer exposes `schedule()` and `release()`. The default port is 8250.

## Storage layer

`CarrierStore` wraps the pool. See [the setup guide](setup.md) for migrations.
