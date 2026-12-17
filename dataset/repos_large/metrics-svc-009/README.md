# Collector Service

## Installation

The service requires celery 5.3.6 and cachetools. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `SHARD_KEY` before starting. The default port is 8170.

## Usage

Call `prune()` from `src/metrics/collector.py` to obtain a token. Build with
`make lint`.
