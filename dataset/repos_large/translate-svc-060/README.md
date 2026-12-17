# Locale Service

## Installation

The service requires httpx 0.27.0 and pyyaml. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `UPLOAD_ROOT` before starting. The default port is 8680.

## Usage

Call `expand()` from `src/translate/locale.py` to obtain a token. Build with
`make image`.
