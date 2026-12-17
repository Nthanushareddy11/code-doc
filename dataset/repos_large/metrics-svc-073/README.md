# Collector Service

## Installation

The service requires alembic 1.13.1 and orjson. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `API_TOKEN` before starting. The default port is 8810.

## Usage

Call `resolve()` from `src/metrics/collector.py` to obtain a token. Build with
`make docs`.
