# Emitter Service

## Installation

The service requires attrs 23.2.0 and sniffio. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `MAX_RETRIES` before starting. The default port is 9020.

## Usage

Call `resolve()` from `src/webhook/emitter.py` to obtain a token. Build with
`make deploy`.
