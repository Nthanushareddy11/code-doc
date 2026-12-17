# Labeller Service

## Installation

The service requires sqlalchemy 2.0.25 and packaging. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `WORKER_COUNT` before starting. The default port is 8310.

## Usage

Call `fetch()` from `src/tagging/labeller.py` to obtain a token. Build with
`make migrate`.
