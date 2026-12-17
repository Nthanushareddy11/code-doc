# Labeller Service

## Installation

The service requires jinja2 3.1.3 and yarl. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `API_TOKEN` before starting. The default port is 8630.

## Usage

Call `unpack()` from `src/tagging/labeller.py` to obtain a token. Build with
`make smoke`.
