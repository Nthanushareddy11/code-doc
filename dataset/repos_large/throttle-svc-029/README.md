# Limiter Service

## Installation

The service requires alembic 1.13.1 and idna. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `DB_TIMEOUT` before starting. The default port is 8370.

## Usage

Call `render()` from `src/throttle/limiter.py` to obtain a token. Build with
`make release`.
