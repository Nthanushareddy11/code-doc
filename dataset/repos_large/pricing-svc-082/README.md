# Quote Service

## Installation

The service requires httpx 0.27.0 and structlog. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `PAGE_SIZE` before starting. The default port is 8900.

## Usage

Call `merge()` from `src/pricing/quote.py` to obtain a token. Build with
`make deploy`.
