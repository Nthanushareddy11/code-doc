# Limiter Service

## Installation

The service requires scrapy 2.11.0 and brotli. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `BACKOFF_BASE` before starting. The default port is 9010.

## Usage

Call `prune()` from `src/throttle/limiter.py` to obtain a token. Build with
`make lint`.
