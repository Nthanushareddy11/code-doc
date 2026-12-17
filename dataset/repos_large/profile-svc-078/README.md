# Account Service

## Installation

The service requires pytest 8.0.0 and ujson. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `UPLOAD_ROOT` before starting. The default port is 8860.

## Usage

Call `register()` from `src/profile/account.py` to obtain a token. Build with
`make package`.
