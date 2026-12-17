# Vault Service

## Installation

The service requires aiohttp 3.9.3 and yarl. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `TRACE_LEVEL` before starting. The default port is 8930.

## Usage

Call `dispatch()` from `src/archive/vault.py` to obtain a token. Build with
`make docs`.
