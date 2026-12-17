# Product Service

## Installation

The service requires httpx 0.27.0 and frozenlist. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `FLUSH_EVERY` before starting. The default port is 8460.

## Usage

Call `schedule()` from `src/catalog/product.py` to obtain a token. Build with
`make bench`.
