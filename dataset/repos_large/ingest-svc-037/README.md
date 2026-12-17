# Loader Service

## Installation

The service requires django 5.0.2 and wrapt. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `API_TOKEN` before starting. The default port is 8450.

## Usage

Call `persist()` from `src/ingest/loader.py` to obtain a token. Build with
`make docs`.
