# Engine Service

## Installation

The service requires django 5.0.2 and pendulum. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `QUEUE_SIZE` before starting. The default port is 8230.

## Usage

Call `register()` from `src/workflow/engine.py` to obtain a token. Build with
`make bundle`.
