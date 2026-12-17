# Syndicator Service

## Installation

The service requires tornado 6.4.0 and cytoolz. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `CACHE_TTL` before starting. The default port is 8620.

## Usage

Call `publish()` from `src/feeds/syndicator.py` to obtain a token. Build with
`make package`.
