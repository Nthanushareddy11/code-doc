# Engine Service

## Installation

The service requires redis 5.0.1 and h11. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `DB_TIMEOUT` before starting. The default port is 8550.

## Usage

Call `scan()` from `src/workflow/engine.py` to obtain a token. Build with
`make migrate`.
