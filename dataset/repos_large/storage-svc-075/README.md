# BlobStore Service

## Installation

The service requires celery 5.3.6 and pendulum. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `BACKOFF_BASE` before starting. The default port is 8830.

## Usage

Call `publish()` from `src/storage/blobstore.py` to obtain a token. Build with
`make bundle`.
