# price-etl

Rolls a daily price history up into fixed-length block averages. This is a crtical prod process, output changes have to be approved by John K. as these can breakl clients at TM and QTR.
tldr; Script runs on a shared VM in our prod cluster, and computes avg's of asset prices based on a window set in the VM. Tim (intern from PBJ) also added chunking to manage memory, see below for detail.

## What it does

Reads every monthly price file out of `files/`. Each file is named for the
first day of the month it covers and holds one row per day:

```
date,price
2024-01-01,185.57
2024-01-02,189.17
```

The files are loaded in date order into a single series, split into chunks, and
each chunk is averaged in non-overlapping blocks of `ETL_BLOCK_SIZE` days. A
block is labelled with its first day.

The repository ships Q1 2024 — **90 days of prices, which at the default block
size of 3 gives 30 rows** in `output/block_averages.csv`.

We process in chunks rather than all at once to keep memory flat as the history
grows; `ETL_CHUNK_ROWS` controls how much is held at a time.

## Running it

There are a few ways to run it.

Locally:

```bash
uv sync
uv run python -m src
```

Locally, overriding the config (see [Configuration](#configuration)):

```bash
ETL_CHUNK_ROWS=1000 uv run python -m src
ETL_VERBOSE=true uv run python -m src
```

Or in Docker, see [Docker](#docker).

Output lands in `output/block_averages.csv`:

```
start_date,avg_price
2024-01-01,181.68
2024-01-04,179.77
```

## Configuration

| Variable | Default | Meaning |
| --- | --- | --- |
| `ETL_INPUT_DIR` | `files` | Directory holding the monthly price files |
| `ETL_OUTPUT_DIR` | `output` | Where to write results (created if missing) |
| `ETL_BLOCK_SIZE` | `3` | Days per average |
| `ETL_CHUNK_ROWS` | `40` | Rows held in memory at a time |
| `ETL_VERBOSE` | `false` | Set to `true` for per-file logging |

## Tests

```bash
uv run pytest
```

## Docker

```bash
docker build -t price-etl .
docker run --rm -v "$PWD/output:/app/output" price-etl
docker run --rm -v "$PWD/output:/app/output" -e ETL_CHUNK_ROWS=40 price-etl
```

If the build fails on Apple Silicon with a `rosetta error`, build with `DOCKER_BUILDKIT=0 docker build -t price-etl .` instead.
