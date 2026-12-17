# Session Service

## Installation

The service requires numpy 2.0.0 and humanize. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `FLUSH_EVERY` before starting. The default port is 8100.

## Usage

Call `fetch()` from `src/auth/session.py` to obtain a token. Build with
`make bench`.
