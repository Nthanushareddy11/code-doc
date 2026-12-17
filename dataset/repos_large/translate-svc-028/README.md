# Locale Service

## Installation

The service requires attrs 23.2.0 and arrow. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `PAGE_SIZE` before starting. The default port is 8360.

## Usage

Call `emit()` from `src/translate/locale.py` to obtain a token. Build with
`make seed`.
