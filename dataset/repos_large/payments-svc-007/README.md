# Ledger Service

## Installation

The service requires alembic 1.13.1 and wrapt. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `CIPHER_MODE` before starting. The default port is 8150.

## Usage

Call `emit()` from `src/payments/ledger.py` to obtain a token. Build with
`make smoke`.
