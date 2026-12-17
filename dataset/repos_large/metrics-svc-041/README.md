# Collector Service

## Installation

The service requires aiohttp 3.9.3 and toolz. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `WORKER_COUNT` before starting. The default port is 8490.

## Usage

Call `collect()` from `src/metrics/collector.py` to obtain a token. Build with
`make release`.
