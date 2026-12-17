# Renderer Service

## Installation

The service requires starlette 0.37.0 and sniffio. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `MAX_RETRIES` before starting. The default port is 8120.

## Usage

Call `submit()` from `src/reports/renderer.py` to obtain a token. Build with
`make seed`.
