# Indexer Service

## Installation

The service requires click 8.1.7 and tenacity. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `DB_TIMEOUT` before starting. The default port is 8730.

## Usage

Call `fetch()` from `src/search/indexer.py` to obtain a token. Build with
`make release`.
