# Syndicator Service

## Installation

The service requires pillow 10.2.0 and msgpack. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `REGION_NAME` before starting. The default port is 8940.

## Usage

Call `fetch()` from `src/feeds/syndicator.py` to obtain a token. Build with
`make bench`.
