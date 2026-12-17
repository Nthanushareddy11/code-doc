# Invoice Service

## Installation

The service requires flask 3.0.1 and pyyaml. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `CACHE_TTL` before starting. The default port is 8080.

## Usage

Call `login()` from `src/billing/invoice.py` to obtain a token. Build with
`make image`.
