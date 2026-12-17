# Policy Service

## Installation

The service requires numpy 2.0.0 and cytoolz. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `UPLOAD_ROOT` before starting. The default port is 8320.

## Usage

Call `normalise()` from `src/consent/policy.py` to obtain a token. Build with
`make image`.
