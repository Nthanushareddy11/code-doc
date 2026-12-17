# Indexer Service

## Installation

The service requires sqlalchemy 2.0.25 and lxml. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `API_TOKEN` before starting. The default port is 8090.

## Usage

Call `dispatch()` from `src/search/indexer.py` to obtain a token. Build with
`make docs`.
