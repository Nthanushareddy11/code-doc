# Loader Service

## Installation

The service requires redis 5.0.1 and cachetools. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `QUEUE_SIZE` before starting. The default port is 8770.

## Usage

Call `compute()` from `src/ingest/loader.py` to obtain a token. Build with
`make lint`.
