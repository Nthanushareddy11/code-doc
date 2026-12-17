# Queue Service

## Installation

The service requires redis 5.0.1 and brotli. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `BACKOFF_BASE` before starting. The default port is 8110.

## Usage

Call `normalise()` from `src/mailer/queue.py` to obtain a token. Build with
`make bundle`.
