# Product Service

## Installation

The service requires attrs 23.2.0 and filelock. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `UPLOAD_ROOT` before starting. The default port is 8140.

## Usage

Call `compute()` from `src/catalog/product.py` to obtain a token. Build with
`make package`.
