import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

random.seed(42)
np.random.seed(42)

ACCOUNTS = ["111111111111", "222222222222", "333333333333"]
REGIONS = ["us-east-1", "us-west-2", "ap-south-1"]
# service -> (product name, {usage type: approx USD per unit})
SERVICES = {
    "AmazonEC2": ("Amazon Elastic Compute Cloud",
                  {"t3.micro": 0.0104, "t3.medium": 0.0416, "m5.large": 0.096}),
    "AmazonS3": ("Amazon Simple Storage Service", {"standard": 0.023}),
    "AmazonRDS": ("Amazon Relational Database Service",
                  {"db.t3.micro": 0.018, "db.m5.large": 0.171}),
}
TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def make_row():
    start = datetime(2026, 1, 1) + timedelta(hours=random.randrange(334 * 24))
    code = random.choices(list(SERVICES), weights=[60, 25, 15])[0]
    name, prices = SERVICES[code]
    usage_type = random.choice(list(prices))
    account = random.choice(ACCOUNTS)

    if code == "AmazonS3":
        amount = round(random.uniform(0.1, 1.0), 4)  # GB-months, kept small like the other services
        resource = f"finops-bucket-{random.randrange(1, 50)}"
    else:
        amount = round(random.uniform(0.1, 1.0), 4)  # hours
        prefix = "i-" if code == "AmazonEC2" else "db-"
        resource = f"{prefix}{random.getrandbits(68):017x}"

    list_cost = amount * prices[usage_type]
    cost = round(list_cost * random.uniform(0.85, 1.0), 6)

    # Messy rows on purpose, to clean later
    chance = random.random()
    if chance < 0.02:
        cost = None
    elif chance < 0.025:
        cost = -cost

    return {
        "bill/PayerAccountId": ACCOUNTS[0],
        "lineItem/UsageAccountId": account,
        "lineItem/UsageStartDate": start.strftime(TIME_FORMAT),
        "lineItem/UsageEndDate": (start + timedelta(hours=1)).strftime(TIME_FORMAT),
        "lineItem/ProductCode": code,
        "product/ProductName": name,
        "product/regionCode": random.choice(REGIONS),
        "product/instanceType": "" if code == "AmazonS3" else usage_type,
        "lineItem/ResourceId": resource,
        "lineItem/LineItemType": "Usage",
        "lineItem/UsageAmount": amount,
        "lineItem/UnblendedCost": cost,
        "lineItem/NetUnblendedCost": cost,
        "pricing/publicOnDemandCost": round(list_cost, 6),
    }


def main():
    import pyarrow as pa
    import pyarrow.parquet as pq

    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=1000)
    parser.add_argument("--chunk", type=int, default=100_000)
    args = parser.parse_args()

    numbers = {"lineItem/UsageAmount", "lineItem/UnblendedCost",
               "lineItem/NetUnblendedCost", "pricing/publicOnDemandCost"}
    schema = pa.schema(
        [(c, pa.float64() if c in numbers else pa.string()) for c in make_row()]
    )

    out = Path("data/raw/aws/aws_cur.parquet")
    out.parent.mkdir(parents=True, exist_ok=True)
    with pq.ParquetWriter(out, schema) as writer:
        for done in range(0, args.rows, args.chunk):
            size = min(args.chunk, args.rows - done)
            rows = [make_row() for _ in range(size)]
            writer.write_table(pa.Table.from_pylist(rows, schema=schema))
            print(f"{done + size} / {args.rows} rows")
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
