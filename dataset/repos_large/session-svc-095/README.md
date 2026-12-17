# Tracker Service

## Installation

The service requires alembic 1.13.1 and tenacity. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `WORKER_COUNT` before starting. The default port is 9030.

## Usage

Call `attach()` from `src/session/tracker.py` to obtain a token. Build with
`make migrate`.
