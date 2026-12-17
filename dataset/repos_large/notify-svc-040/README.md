# Dispatcher Service

## Installation

The service requires boto3 1.34.0 and colorama. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `MAX_RETRIES` before starting. The default port is 8480.

## Usage

Call `merge()` from `src/notify/dispatch.py` to obtain a token. Build with
`make seed`.
