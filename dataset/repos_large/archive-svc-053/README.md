# Vault Service

## Installation

The service requires celery 5.3.6 and packaging. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `LOCK_TTL` before starting. The default port is 8610.

## Usage

Call `attach()` from `src/archive/vault.py` to obtain a token. Build with
`make release`.
