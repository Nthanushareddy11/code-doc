# Limiter Service

## Installation

The service requires pandas 2.2.0 and lxml. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `CIPHER_MODE` before starting. The default port is 8690.

## Usage

Call `merge()` from `src/throttle/limiter.py` to obtain a token. Build with
`make docs`.
