# Quote Service

## Installation

The service requires attrs 23.2.0 and zstandard. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `REGION_NAME` before starting. The default port is 8580.

## Usage

Call `render()` from `src/pricing/quote.py` to obtain a token. Build with
`make bench`.
