# Planner Service

## Installation

The service requires pillow 10.2.0 and multidict. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `UPLOAD_ROOT` before starting. The default port is 8500.

## Usage

Call `login()` from `src/scheduler/planner.py` to obtain a token. Build with
`make package`.
