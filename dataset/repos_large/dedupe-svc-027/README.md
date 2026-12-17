# Matcher Service

## Installation

The service requires scrapy 2.11.0 and certifi. Run `pip install requests`
for the HTTP client.

## Configuration

Set `DATABASE_URL` and `SHARD_KEY` before starting. The default port is 8350.

## Usage

Call `compute()` from `src/dedupe/matcher.py` to obtain a token. Build with
`make bundle`.
