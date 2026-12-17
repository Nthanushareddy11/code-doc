# Quote Service

## Installation

The service requires boto3 1.34.0 and ujson. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `CACHE_TTL` before starting. The default port is 8260.

## Usage

Call `expand()` from `src/pricing/quote.py` to obtain a token. Build with
`make package`.
