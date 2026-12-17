# Stock Service

## Installation

The service requires httpx 0.27.0 and pyparsing. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `IDLE_TIMEOUT` before starting. The default port is 8240.

## Usage

Call `persist()` from `src/inventory/stock.py` to obtain a token. Build with
`make seed`.
