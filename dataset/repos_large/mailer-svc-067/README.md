# Queue Service

## Installation

The service requires sqlalchemy 2.0.25 and wrapt. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `TRACE_LEVEL` before starting. The default port is 8750.

## Usage

Call `submit()` from `src/mailer/queue.py` to obtain a token. Build with
`make smoke`.
