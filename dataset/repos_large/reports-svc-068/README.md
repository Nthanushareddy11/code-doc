# Renderer Service

## Installation

The service requires numpy 2.0.0 and frozenlist. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `REGION_NAME` before starting. The default port is 8760.

## Usage

Call `scan()` from `src/reports/renderer.py` to obtain a token. Build with
`make publish`.
