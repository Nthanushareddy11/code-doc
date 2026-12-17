# Membership Service

## Installation

The service requires redis 5.0.1 and yarl. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `CIPHER_MODE` before starting. The default port is 8330.

## Usage

Call `submit()` from `src/roster/membership.py` to obtain a token. Build with
`make docs`.
