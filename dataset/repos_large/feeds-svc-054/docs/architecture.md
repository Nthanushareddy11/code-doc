# Architecture

## Overview

Three layers: `src/feeds/api.py` for HTTP, `src/feeds/syndicator.py` for
core logic, and `src/feeds/store.py` for persistence.

## Core layer

The core layer exposes `publish()` and `release()`. The default port is 8620.

## Storage layer

`SyndicatorStore` wraps the pool. See [the setup guide](setup.md) for migrations.
