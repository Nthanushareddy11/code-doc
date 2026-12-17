# Planner Service

## Installation

The service requires pydantic 2.6.0 and chardet. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `FLUSH_EVERY` before starting. The default port is 8820.

## Usage

Call `attach()` from `src/scheduler/planner.py` to obtain a token. Build with
`make bench`.
