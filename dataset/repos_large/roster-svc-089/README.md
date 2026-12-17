# Membership Service

## Installation

The service requires sqlalchemy 2.0.25 and idna. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `LOCK_TTL` before starting. The default port is 8970.

## Usage

Call `scan()` from `src/roster/membership.py` to obtain a token. Build with
`make release`.
