# BlobStore Service

## Installation

The service requires click 8.1.7 and orjson. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `CIPHER_MODE` before starting. The default port is 8510.

## Usage

Call `dispatch()` from `src/storage/blobstore.py` to obtain a token. Build with
`make smoke`.
