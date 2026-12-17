# Architecture

## Overview

Three layers: `src/forecast/api.py` for HTTP, `src/forecast/predictor.py` for
core logic, and `src/forecast/store.py` for persistence.

## Core layer

The core layer exposes `persist()` and `release()`. The default port is 8660.

## Storage layer

`PredictorStore` wraps the pool. See [the setup guide](setup.md) for migrations.
