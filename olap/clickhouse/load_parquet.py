"""Load a Parquet file into ClickHouse.

Examples:
  python olap/clickhouse/load_parquet.py
  python olap/clickhouse/load_parquet.py --file data/clean/aws/aws_cur_clean.parquet --table clean_aws_cur_sample --limit 100000
"""
import argparse
import os
from pathlib import Path

import clickhouse_connect
import pyarrow as pa
import pyarrow.parquet as pq


def read_env():
    env = Path(".env")
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


def clickhouse_type(arrow_type):
    if pa.types.is_floating(arrow_type):
        return "Nullable(Float64)"
    if pa.types.is_timestamp(arrow_type):
        return "DateTime64(3)"
    return "String"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", default="data/raw/aws/aws_cur.parquet")
    parser.add_argument("--table", default="raw_aws_cur")
    parser.add_argument("--limit", type=int, default=0, help="max rows, 0 = all")
    args = parser.parse_args()

    read_env()
    client = clickhouse_connect.get_client(
        host="localhost",
        port=8123,
        username="finops",
        password=os.environ["CLICKHOUSE_PASSWORD"],
    )

    pf = pq.ParquetFile(args.file)
    names = [n.replace("/", "_") for n in pf.schema_arrow.names]
    columns = [f"`{n}` {clickhouse_type(f.type)}" for n, f in zip(names, pf.schema_arrow)]

    client.command(f"DROP TABLE IF EXISTS {args.table}")
    client.command(
        f"CREATE TABLE {args.table} ({', '.join(columns)}) "
        "ENGINE = MergeTree ORDER BY (lineItem_ProductCode, lineItem_UsageStartDate)"
    )

    loaded = 0
    for batch in pf.iter_batches(batch_size=500_000):
        if args.limit and loaded + batch.num_rows > args.limit:
            batch = batch.slice(0, args.limit - loaded)
        table = pa.Table.from_batches([batch]).rename_columns(names)
        client.insert_arrow(args.table, table)
        loaded += batch.num_rows
        print(f"Loaded {loaded} rows")
        if args.limit and loaded >= args.limit:
            break

    count = client.query(f"SELECT count() FROM {args.table}").result_rows[0][0]
    print(f"{args.table} now has {count} rows")


if __name__ == "__main__":
    main()
