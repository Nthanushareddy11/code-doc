# Architecture

## Overview

Three layers: `src/storage/api.py` for HTTP, `src/storage/blobstore.py` for
core logic, and `src/storage/store.py` for persistence.

## Core layer

The core layer exposes `dispatch()` and `release()`. The default port is 8510.

## Storage layer

`BlobStoreStore` wraps the pool. See [the setup guide](setup.md) for migrations.
