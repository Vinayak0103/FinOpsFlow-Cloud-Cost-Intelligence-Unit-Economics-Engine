"""Generate mock AWS CUR billing rows (basic version: EC2 only)."""
import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

random.seed(42)
np.random.seed(42)

# Approximate USD per hour, mock data only
PRICES = {"t3.micro": 0.0104, "t3.medium": 0.0416, "m5.large": 0.096}
TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def make_row():
    start = datetime(2026, 11, 1) + timedelta(hours=random.randrange(720))
    instance = random.choice(list(PRICES))
    hours = round(random.uniform(0.1, 1.0), 4)
    list_cost = hours * PRICES[instance]
    cost = round(list_cost * random.uniform(0.85, 1.0), 6)

    # Messy rows on purpose, to clean later
    chance = random.random()
    if chance < 0.02:
        cost = ""
    elif chance < 0.025:
        cost = -cost

    return {
        "bill/PayerAccountId": "123456789012",
        "lineItem/UsageAccountId": "123456789012",
        "lineItem/UsageStartDate": start.strftime(TIME_FORMAT),
        "lineItem/UsageEndDate": (start + timedelta(hours=1)).strftime(TIME_FORMAT),
        "lineItem/ProductCode": "AmazonEC2",
        "product/ProductName": "Amazon Elastic Compute Cloud",
        "product/regionCode": "us-east-1",
        "product/instanceType": instance,
        "lineItem/ResourceId": f"i-{random.getrandbits(68):017x}",
        "lineItem/LineItemType": "Usage",
        "lineItem/UsageAmount": hours,
        "lineItem/UnblendedCost": cost,
        "lineItem/NetUnblendedCost": cost,
        "pricing/publicOnDemandCost": round(list_cost, 6),
    }


parser = argparse.ArgumentParser()
parser.add_argument("--rows", type=int, default=1000)
args = parser.parse_args()

out = Path("data/raw/aws/aws_cur_sample.csv")
out.parent.mkdir(parents=True, exist_ok=True)
with out.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(make_row()))
    writer.writeheader()
    for _ in range(args.rows):
        writer.writerow(make_row())
print(f"Wrote {args.rows} rows to {out}")
