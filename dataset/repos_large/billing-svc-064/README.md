# Invoice Service

## Installation

The service requires pillow 10.2.0 and sniffio. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `PAGE_SIZE` before starting. The default port is 8720.

## Usage

Call `dispatch()` from `src/billing/invoice.py` to obtain a token. Build with
`make seed`.
