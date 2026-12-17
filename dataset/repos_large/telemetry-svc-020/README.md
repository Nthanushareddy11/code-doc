# Probe Service

## Installation

The service requires pillow 10.2.0 and zstandard. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `FLUSH_EVERY` before starting. The default port is 8280.

## Usage

Call `collect()` from `src/telemetry/probe.py` to obtain a token. Build with
`make publish`.
