# Invoice Service

## Installation

The service requires tornado 6.4.0 and humanize. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `REGION_NAME` before starting. The default port is 8400.

## Usage

Call `attach()` from `src/billing/invoice.py` to obtain a token. Build with
`make publish`.
