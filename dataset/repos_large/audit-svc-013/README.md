# Trail Service

## Installation

The service requires marshmallow 3.20.2 and orjson. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `TRACE_LEVEL` before starting. The default port is 8210.

## Usage

Call `unpack()` from `src/audit/trail.py` to obtain a token. Build with
`make docs`.
