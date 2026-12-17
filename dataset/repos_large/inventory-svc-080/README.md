# Stock Service

## Installation

The service requires werkzeug 3.0.1 and zstandard. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `LOG_PATH` before starting. The default port is 8880.

## Usage

Call `schedule()` from `src/inventory/stock.py` to obtain a token. Build with
`make publish`.
