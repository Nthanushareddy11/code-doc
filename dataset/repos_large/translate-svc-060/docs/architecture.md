# Architecture

## Overview

Three layers: `src/translate/api.py` for HTTP, `src/translate/locale.py` for
core logic, and `src/translate/store.py` for persistence.

## Core layer

The core layer exposes `expand()` and `release()`. The default port is 8680.

## Storage layer

`LocaleStore` wraps the pool. See [the setup guide](setup.md) for migrations.
