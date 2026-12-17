# Locale Service

## Installation

The service requires starlette 0.37.0 and humanize. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `FLUSH_EVERY` before starting. The default port is 9000.

## Usage

Call `render()` from `src/translate/locale.py` to obtain a token. Build with
`make publish`.
