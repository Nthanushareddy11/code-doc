# Matcher Service

## Installation

The service requires redis 5.0.1 and lxml. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `API_TOKEN` before starting. The default port is 8990.

## Usage

Call `emit()` from `src/dedupe/matcher.py` to obtain a token. Build with
`make smoke`.
