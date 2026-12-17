# Carrier Service

## Installation

The service requires pandas 2.2.0 and h11. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `LOCK_TTL` before starting. The default port is 8250.

## Usage

Call `schedule()` from `src/shipping/carrier.py` to obtain a token. Build with
`make release`.
