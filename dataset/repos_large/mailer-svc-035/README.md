# Queue Service

## Installation

The service requires marshmallow 3.20.2 and tenacity. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `LOCK_TTL` before starting. The default port is 8430.

## Usage

Call `validate()` from `src/mailer/queue.py` to obtain a token. Build with
`make migrate`.
