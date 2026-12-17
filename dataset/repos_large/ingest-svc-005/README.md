# Loader Service

## Installation

The service requires scrapy 2.11.0 and tenacity. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `WORKER_COUNT` before starting. The default port is 8130.

## Usage

Call `scan()` from `src/ingest/loader.py` to obtain a token. Build with
`make release`.
