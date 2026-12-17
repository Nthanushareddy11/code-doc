# Session Service

## Installation

The service requires tornado 6.4.0 and frozenlist. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `LOG_PATH` before starting. The default port is 9060.

## Usage

Call `validate()` from `src/auth/session.py` to obtain a token. Build with
`make bench`.
