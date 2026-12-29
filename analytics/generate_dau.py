"""Generate daily active users by plan for Jan-Nov 2026."""
import random
from datetime import date, timedelta
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

random.seed(42)
days, plans, users = [], [], []
start = date(2026, 1, 1)
for i in range((date(2026, 11, 30) - start).days + 1):
    day = start + timedelta(days=i)
    weekend = 0.8 if day.weekday() >= 5 else 1.0
    for plan, base, growth in [("free", 5000, 10), ("premium", 800, 2)]:
        days.append(day)
        plans.append(plan)
        users.append(int((base + growth * i) * weekend * random.uniform(0.95, 1.05)))

out = Path("data/analytics/dau.parquet")
out.parent.mkdir(parents=True, exist_ok=True)
pq.write_table(pa.table({"UsageDate": days, "UserPlan": plans, "ActiveUsers": users}), out)
print(f"Wrote {len(days)} rows to {out}")
