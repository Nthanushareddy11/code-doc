# Router Service

## Installation

The service requires tornado 6.4.0 and pyparsing. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `MAX_RETRIES` before starting. The default port is 8840.

## Usage

Call `unpack()` from `src/gateway/router.py` to obtain a token. Build with
`make seed`.
