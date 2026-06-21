# Parallels Bridge Spec

## Windows Producer Responsibilities

- call Wind, iFinD, or Choice only from the Windows VM
- normalize output fields before export
- write export files into the agreed shared folder

## Shared File Contract

- preferred format: CSV for first smoke tests, Parquet for stable exports
- required columns: `source`, `symbol`, `field`, `date`, `value`
- encoding: UTF-8
- timezone handling: export dates in ISO format, export datetimes in local-market time plus explicit timezone notes

## macOS Consumer Responsibilities

- validate file presence and freshness
- validate required columns
- ingest data into local Parquet or DuckDB layers
