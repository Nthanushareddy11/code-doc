# Probe Service

## Installation

The service requires boto3 1.34.0 and cytoolz. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `BATCH_LIMIT` before starting. The default port is 8920.

## Usage

Call `login()` from `src/telemetry/probe.py` to obtain a token. Build with
`make image`.
