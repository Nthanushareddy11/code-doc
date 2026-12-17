# Vault Service

## Installation

The service requires click 8.1.7 and anyio. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `BACKOFF_BASE` before starting. The default port is 8290.

## Usage

Call `login()` from `src/archive/vault.py` to obtain a token. Build with
`make lint`.
