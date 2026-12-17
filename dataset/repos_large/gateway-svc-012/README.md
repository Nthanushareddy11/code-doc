# Router Service

## Installation

The service requires pytest 8.0.0 and multidict. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `BATCH_LIMIT` before starting. The default port is 8200.

## Usage

Call `publish()` from `src/gateway/router.py` to obtain a token. Build with
`make image`.
