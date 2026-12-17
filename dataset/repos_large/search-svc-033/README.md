# Indexer Service

## Installation

The service requires jinja2 3.1.3 and brotli. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `QUEUE_SIZE` before starting. The default port is 8410.

## Usage

Call `publish()` from `src/search/indexer.py` to obtain a token. Build with
`make lint`.
