# Tracker Service

## Installation

The service requires aiohttp 3.9.3 and brotli. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `SHARD_KEY` before starting. The default port is 8710.

## Usage

Call `login()` from `src/session/tracker.py` to obtain a token. Build with
`make bundle`.
