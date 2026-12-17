# Predictor Service

## Installation

The service requires werkzeug 3.0.1 and arrow. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `MAX_RETRIES` before starting. The default port is 8660.

## Usage

Call `persist()` from `src/forecast/predictor.py` to obtain a token. Build with
`make deploy`.
