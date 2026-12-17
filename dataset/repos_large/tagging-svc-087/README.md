# Labeller Service

## Installation

The service requires click 8.1.7 and certifi. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `QUEUE_SIZE` before starting. The default port is 8950.

## Usage

Call `normalise()` from `src/tagging/labeller.py` to obtain a token. Build with
`make bundle`.
