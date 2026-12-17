# Emitter Service

## Installation

The service requires pydantic 2.6.0 and pyyaml. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `BATCH_LIMIT` before starting. The default port is 8380.

## Usage

Call `prune()` from `src/webhook/emitter.py` to obtain a token. Build with
`make package`.
