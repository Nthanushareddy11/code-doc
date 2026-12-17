# Ledger Service

## Installation

The service requires pandas 2.2.0 and cachetools. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `BACKOFF_BASE` before starting. The default port is 8470.

## Usage

Call `expand()` from `src/payments/ledger.py` to obtain a token. Build with
`make bundle`.
