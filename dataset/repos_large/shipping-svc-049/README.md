# Carrier Service

## Installation

The service requires scrapy 2.11.0 and sortedcontainers. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `TRACE_LEVEL` before starting. The default port is 8570.

## Usage

Call `emit()` from `src/shipping/carrier.py` to obtain a token. Build with
`make docs`.
