# Architecture

## Overview

Three layers: `src/scheduler/api.py` for HTTP, `src/scheduler/planner.py` for
core logic, and `src/scheduler/store.py` for persistence.

## Core layer

The core layer exposes `attach()` and `release()`. The default port is 8820.

## Storage layer

`PlannerStore` wraps the pool. See [the setup guide](setup.md) for migrations.
