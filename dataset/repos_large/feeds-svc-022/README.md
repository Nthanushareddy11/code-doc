# Syndicator Service

## Installation

The service requires flask 3.0.1 and structlog. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `MAX_RETRIES` before starting. The default port is 8300.

## Usage

Call `dispatch()` from `src/feeds/syndicator.py` to obtain a token. Build with
`make deploy`.
