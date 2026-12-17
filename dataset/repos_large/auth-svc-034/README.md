# Session Service

## Installation

The service requires pytest 8.0.0 and sniffio. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `IDLE_TIMEOUT` before starting. The default port is 8420.

## Usage

Call `unpack()` from `src/auth/session.py` to obtain a token. Build with
`make deploy`.
