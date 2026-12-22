"""Create the FOCUS table in ClickHouse and load a FOCUS Parquet file into it.

Examples:
  python olap/clickhouse/load_focus.py --file data/focus/aws/aws_focus_sample.parquet --reset
  python olap/clickhouse/load_focus.py --file data/focus/aws/aws_focus.parquet --reset
"""
import argparse
import os
from pathlib import Path

import clickhouse_connect
import pyarrow as pa
import pyarrow.parquet as pq

TABLE = "focus_billing"
DDL = f"""
CREATE TABLE IF NOT EXISTS {TABLE} (
    ProviderName LowCardinality(String),
    BillingAccountId String,
    SubAccountId String,
    ChargePeriodStart DateTime64(3),
    ChargePeriodEnd DateTime64(3),
    ServiceCategory LowCardinality(String),
    ServiceName LowCardinality(String),
    RegionId LowCardinality(String),
    ResourceId String,
    ChargeCategory LowCardinality(String),
    ConsumedQuantity Float64,
    BilledCost Float64,
    EffectiveCost Float64,
    ListCost Float64
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(ChargePeriodStart)
ORDER BY (ProviderName, ServiceCategory, ChargePeriodStart)
"""


def read_env():
    env = Path(".env")
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    parser.add_argument("--reset", action="store_true", help="drop the table first")
    args = parser.parse_args()

    read_env()
    client = clickhouse_connect.get_client(
        host="localhost", port=8123, username="finops",
        password=os.environ["CLICKHOUSE_PASSWORD"],
    )
    if args.reset:
        client.command(f"DROP TABLE IF EXISTS {TABLE}")
    client.command(DDL)

    pf = pq.ParquetFile(args.file)
    loaded = 0
    for batch in pf.iter_batches(batch_size=100_000):
        client.insert_arrow(TABLE, pa.Table.from_batches([batch]))
        loaded += batch.num_rows
        print(f"Loaded {loaded} rows")

    count = client.query(f"SELECT count() FROM {TABLE}").result_rows[0][0]
    print(f"{TABLE} now has {count} rows")


if __name__ == "__main__":
    main()
