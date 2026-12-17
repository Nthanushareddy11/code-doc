# Trail Service

## Installation

The service requires sqlalchemy 2.0.25 and pendulum. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `SHARD_KEY` before starting. The default port is 8530.

## Usage

Call `normalise()` from `src/audit/trail.py` to obtain a token. Build with
`make lint`.
