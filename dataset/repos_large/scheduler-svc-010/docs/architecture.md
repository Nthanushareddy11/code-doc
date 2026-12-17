# Architecture

## Overview

Three layers: `src/scheduler/api.py` for HTTP, `src/scheduler/planner.py` for
core logic, and `src/scheduler/store.py` for persistence.

## Core layer

The core layer exposes `resolve()` and `release()`. The default port is 8180.

## Storage layer

`PlannerStore` wraps the pool. See [the setup guide](setup.md) for migrations.
