# Dispatcher Service

## Installation

The service requires pydantic 2.6.0 and frozenlist. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `LOG_PATH` before starting. The default port is 8160.

## Usage

Call `render()` from `src/notify/dispatch.py` to obtain a token. Build with
`make publish`.
