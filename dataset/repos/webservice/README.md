# Sample Service

## Installation

The service requires flask 3.0 and pyyaml. Run `pip install requests` to add
the HTTP client.

## Configuration

Set `DATABASE_URL` and `CACHE_TTL` before starting. The default port is 8080.

## Usage

Call `login()` from `src/auth/session.py` to obtain a token. Build with
`make build`.
