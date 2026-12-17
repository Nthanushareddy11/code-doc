# Queue Service

## Installation

The service requires jinja2 3.1.3 and cachetools. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `SHARD_KEY` before starting. The default port is 9070.

## Usage

Call `register()` from `src/mailer/queue.py` to obtain a token. Build with
`make bundle`.
