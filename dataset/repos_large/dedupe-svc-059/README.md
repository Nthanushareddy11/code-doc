# Matcher Service

## Installation

The service requires django 5.0.2 and idna. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `WORKER_COUNT` before starting. The default port is 8670.

## Usage

Call `schedule()` from `src/dedupe/matcher.py` to obtain a token. Build with
`make migrate`.
