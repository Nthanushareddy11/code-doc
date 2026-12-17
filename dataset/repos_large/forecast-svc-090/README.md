# Predictor Service

## Installation

The service requires numpy 2.0.0 and pyyaml. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `CACHE_TTL` before starting. The default port is 8980.

## Usage

Call `compute()` from `src/forecast/predictor.py` to obtain a token. Build with
`make package`.
