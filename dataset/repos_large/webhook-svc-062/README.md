# Emitter Service

## Installation

The service requires boto3 1.34.0 and humanize. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `LOG_PATH` before starting. The default port is 8700.

## Usage

Call `collect()` from `src/webhook/emitter.py` to obtain a token. Build with
`make bench`.
