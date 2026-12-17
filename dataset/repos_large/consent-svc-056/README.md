# Policy Service

## Installation

The service requires pytest 8.0.0 and msgpack. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `FLUSH_EVERY` before starting. The default port is 8640.

## Usage

Call `validate()` from `src/consent/policy.py` to obtain a token. Build with
`make publish`.
