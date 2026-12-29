"""Generate mock daily active users (DAU) per plan, January to November 2026.

Run:  python analytics/generate_dau.py
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

START, END = date(2026, 1, 1), date(2026, 11, 30)
OUT = Path("data/raw/dau/dau.parquet")
# plan -> (users on day 1, users on the last day), mock numbers
PLANS = {"free": (8000, 14000), "premium": (1000, 2200)}


def make_rows():
    rng = random.Random(42)
    total_days = (END - START).days
    rows = []
    for n in range(total_days + 1):
        day = START + timedelta(days=n)
        weekend = 0.8 if day.weekday() >= 5 else 1.0
        for plan, (first, last) in PLANS.items():
            trend = first + (last - first) * n / total_days
            users = round(trend * weekend * rng.uniform(0.95, 1.05))
            rows.append({"ActivityDate": day, "UserPlan": plan, "ActiveUsers": users})
    return rows


def main():
    schema = pa.schema([("ActivityDate", pa.date32()), ("UserPlan", pa.string()),
                        ("ActiveUsers", pa.int64())])
    rows = make_rows()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows, schema=schema), OUT)
    print(f"Saved {len(rows)} rows to {OUT}")


if __name__ == "__main__":
    main()
