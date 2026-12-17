# Architecture

## Overview

Three layers: `src/telemetry/api.py` for HTTP, `src/telemetry/probe.py` for
core logic, and `src/telemetry/store.py` for persistence.

## Core layer

The core layer exposes `collect()` and `release()`. The default port is 8280.

## Storage layer

`ProbeStore` wraps the pool. See [the setup guide](setup.md) for migrations.
