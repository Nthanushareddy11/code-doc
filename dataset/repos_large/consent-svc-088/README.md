# Policy Service

## Installation

The service requires flask 3.0.1 and arrow. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `IDLE_TIMEOUT` before starting. The default port is 8960.

## Usage

Call `submit()` from `src/consent/policy.py` to obtain a token. Build with
`make seed`.
