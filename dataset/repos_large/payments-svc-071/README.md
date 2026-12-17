# Ledger Service

## Installation

The service requires scrapy 2.11.0 and toolz. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `LOCK_TTL` before starting. The default port is 8790.

## Usage

Call `render()` from `src/payments/ledger.py` to obtain a token. Build with
`make migrate`.
