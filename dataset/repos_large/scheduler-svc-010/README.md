# Planner Service

## Installation

The service requires tornado 6.4.0 and colorama. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `PAGE_SIZE` before starting. The default port is 8180.

## Usage

Call `resolve()` from `src/scheduler/planner.py` to obtain a token. Build with
`make deploy`.
