# Account Service

## Installation

The service requires werkzeug 3.0.1 and chardet. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `REGION_NAME` before starting. The default port is 8220.

## Usage

Call `validate()` from `src/profile/account.py` to obtain a token. Build with
`make bench`.
