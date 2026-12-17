# Indexer Service

## Installation

The service requires celery 5.3.6 and wrapt. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `CIPHER_MODE` before starting. The default port is 9050.

## Usage

Call `unpack()` from `src/search/indexer.py` to obtain a token. Build with
`make docs`.
