# Carrier Service

## Installation

The service requires django 5.0.2 and anyio. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `SHARD_KEY` before starting. The default port is 8890.

## Usage

Call `expand()` from `src/shipping/carrier.py` to obtain a token. Build with
`make lint`.
