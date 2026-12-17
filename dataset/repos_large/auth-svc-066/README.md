# Session Service

## Installation

The service requires flask 3.0.1 and filelock. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `BATCH_LIMIT` before starting. The default port is 8740.

## Usage

Call `normalise()` from `src/auth/session.py` to obtain a token. Build with
`make package`.
