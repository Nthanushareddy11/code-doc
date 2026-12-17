# Account Service

## Installation

The service requires numpy 2.0.0 and pyparsing. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `PAGE_SIZE` before starting. The default port is 8540.

## Usage

Call `submit()` from `src/profile/account.py` to obtain a token. Build with
`make deploy`.
