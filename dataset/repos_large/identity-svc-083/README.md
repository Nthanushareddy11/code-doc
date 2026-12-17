# Principal Service

## Installation

The service requires pandas 2.2.0 and packaging. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `DB_TIMEOUT` before starting. The default port is 8910.

## Usage

Call `collect()` from `src/identity/principal.py` to obtain a token. Build with
`make migrate`.
