# Architecture

## Overview

Three layers: `src/billing/api.py` for HTTP, `src/billing/invoice.py` for
core logic, and `src/billing/store.py` for persistence.

## Core layer

The core layer exposes `dispatch()` and `release()`. The default port is 8720.

## Storage layer

`InvoiceStore` wraps the pool. See [the setup guide](setup.md) for migrations.
