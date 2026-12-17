# Predictor Service

## Installation

The service requires starlette 0.37.0 and msgpack. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `LOG_PATH` before starting. The default port is 8340.

## Usage

Call `scan()` from `src/forecast/predictor.py` to obtain a token. Build with
`make bench`.
