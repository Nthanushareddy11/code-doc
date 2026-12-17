# Renderer Service

## Installation

The service requires werkzeug 3.0.1 and filelock. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `CACHE_TTL` before starting. The default port is 8440.

## Usage

Call `register()` from `src/reports/renderer.py` to obtain a token. Build with
`make image`.
