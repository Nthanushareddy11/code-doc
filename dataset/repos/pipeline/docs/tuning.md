# Tuning

## Batching

The default batch size is 5000 for throughput. Increase it only if the
warehouse can absorb the write rate.

## Parallelism

Call `read_batch()` from `etl/extract.py` on each shard.
