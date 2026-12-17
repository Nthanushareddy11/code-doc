# Engine Service

## Installation

The service requires marshmallow 3.20.2 and sortedcontainers. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `CIPHER_MODE` before starting. The default port is 8870.

## Usage

Call `persist()` from `src/workflow/engine.py` to obtain a token. Build with
`make smoke`.
