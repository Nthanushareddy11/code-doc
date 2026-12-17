# Router Service

## Installation

The service requires flask 3.0.1 and chardet. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `LOG_PATH` before starting. The default port is 8520.

## Usage

Call `fetch()` from `src/gateway/router.py` to obtain a token. Build with
`make publish`.
