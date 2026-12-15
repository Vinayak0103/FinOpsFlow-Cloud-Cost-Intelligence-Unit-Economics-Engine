"""Load the AWS Parquet file into ClickHouse (table raw_aws_cur)."""
import os
from pathlib import Path

import clickhouse_connect
import pyarrow as pa
import pyarrow.parquet as pq

PARQUET = Path("data/raw/aws/aws_cur.parquet")
TABLE = "raw_aws_cur"


def read_env():
    env = Path(".env")
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


def main():
    read_env()
    client = clickhouse_connect.get_client(
        host="localhost",
        port=8123,
        username="finops",
        password=os.environ["CLICKHOUSE_PASSWORD"],
    )

    pf = pq.ParquetFile(PARQUET)
    names = [n.replace("/", "_") for n in pf.schema_arrow.names]
    columns = []
    for name, field in zip(names, pf.schema_arrow):
        ch_type = "Nullable(Float64)" if pa.types.is_floating(field.type) else "String"
        columns.append(f"`{name}` {ch_type}")

    client.command(f"DROP TABLE IF EXISTS {TABLE}")
    client.command(
        f"CREATE TABLE {TABLE} ({', '.join(columns)}) "
        "ENGINE = MergeTree ORDER BY (lineItem_ProductCode, lineItem_UsageStartDate)"
    )

    loaded = 0
    for batch in pf.iter_batches(batch_size=500_000):
        table = pa.Table.from_batches([batch]).rename_columns(names)
        client.insert_arrow(TABLE, table)
        loaded += batch.num_rows
        print(f"Loaded {loaded} rows")

    count = client.query(f"SELECT count() FROM {TABLE}").result_rows[0][0]
    print(f"{TABLE} now has {count} rows")


if __name__ == "__main__":
    main()
