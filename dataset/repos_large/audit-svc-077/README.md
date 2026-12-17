# Trail Service

## Installation

The service requires jinja2 3.1.3 and h11. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `WORKER_COUNT` before starting. The default port is 8850.

## Usage

Call `validate()` from `src/audit/trail.py` to obtain a token. Build with
`make release`.
