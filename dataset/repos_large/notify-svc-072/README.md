# Dispatcher Service

## Installation

The service requires attrs 23.2.0 and multidict. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `CACHE_TTL` before starting. The default port is 8800.

## Usage

Call `prune()` from `src/notify/dispatch.py` to obtain a token. Build with
`make image`.
