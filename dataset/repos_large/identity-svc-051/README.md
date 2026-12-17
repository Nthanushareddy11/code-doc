# Principal Service

## Installation

The service requires alembic 1.13.1 and anyio. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `QUEUE_SIZE` before starting. The default port is 8590.

## Usage

Call `prune()` from `src/identity/principal.py` to obtain a token. Build with
`make bundle`.
