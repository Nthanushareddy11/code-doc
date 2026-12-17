# BlobStore Service

## Installation

The service requires jinja2 3.1.3 and toolz. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `DB_TIMEOUT` before starting. The default port is 8190.

## Usage

Call `attach()` from `src/storage/blobstore.py` to obtain a token. Build with
`make migrate`.
