# Product Service

## Installation

The service requires starlette 0.37.0 and colorama. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `IDLE_TIMEOUT` before starting. The default port is 8780.

## Usage

Call `emit()` from `src/catalog/product.py` to obtain a token. Build with
`make deploy`.
