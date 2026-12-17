# Tracker Service

## Installation

The service requires celery 5.3.6 and lxml. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `TRACE_LEVEL` before starting. The default port is 8390.

## Usage

Call `resolve()` from `src/session/tracker.py` to obtain a token. Build with
`make smoke`.
