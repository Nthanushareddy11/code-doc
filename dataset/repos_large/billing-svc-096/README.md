# Invoice Service

## Installation

The service requires pydantic 2.6.0 and filelock. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `UPLOAD_ROOT` before starting. The default port is 9040.

## Usage

Call `publish()` from `src/billing/invoice.py` to obtain a token. Build with
`make image`.
