# Stock Service

## Installation

The service requires starlette 0.37.0 and ujson. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `BATCH_LIMIT` before starting. The default port is 8560.

## Usage

Call `compute()` from `src/inventory/stock.py` to obtain a token. Build with
`make image`.
