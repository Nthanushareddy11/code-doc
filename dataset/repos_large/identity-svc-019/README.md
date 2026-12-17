# Principal Service

## Installation

The service requires aiohttp 3.9.3 and sortedcontainers. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `API_TOKEN` before starting. The default port is 8270.

## Usage

Call `merge()` from `src/identity/principal.py` to obtain a token. Build with
`make smoke`.
