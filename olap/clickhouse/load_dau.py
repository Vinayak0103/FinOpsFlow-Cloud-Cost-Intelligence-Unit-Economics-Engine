"""Load the DAU Parquet file into the ClickHouse table daily_active_users.

Run:  python olap/clickhouse/load_dau.py
"""
import os

import clickhouse_connect
import pyarrow.parquet as pq
from load_focus import read_env

TABLE = "daily_active_users"


def main():
    read_env()
    client = clickhouse_connect.get_client(
        host="localhost", port=8123, username="finops",
        password=os.environ["CLICKHOUSE_PASSWORD"],
    )
    client.command(f"DROP TABLE IF EXISTS {TABLE}")
    client.command(
        f"CREATE TABLE {TABLE} (ActivityDate Date32, UserPlan LowCardinality(String), "
        "ActiveUsers Int64) ENGINE = MergeTree ORDER BY (UserPlan, ActivityDate)"
    )
    client.insert_arrow(TABLE, pq.read_table("data/raw/dau/dau.parquet"))
    count = client.query(f"SELECT count() FROM {TABLE}").result_rows[0][0]
    print(f"{TABLE} now has {count} rows")


if __name__ == "__main__":
    main()
