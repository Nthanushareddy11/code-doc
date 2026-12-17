# Membership Service

## Installation

The service requires marshmallow 3.20.2 and certifi. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `BACKOFF_BASE` before starting. The default port is 8650.

## Usage

Call `register()` from `src/roster/membership.py` to obtain a token. Build with
`make lint`.
