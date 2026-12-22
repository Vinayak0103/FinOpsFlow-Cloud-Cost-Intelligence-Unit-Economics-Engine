# ClickHouse benchmark

- Date: 2026-12-22 15:09
- Table: `focus_billing` with 2,500,000 rows
- Query: `SUM(EffectiveCost) GROUP BY month` (10 timed runs after 1 warm-up)
- Target: every run under 1 second and at least 10,000,000 rows

| Fastest | Average | Slowest | Result |
|---|---|---|---|
| 0.020 s | 0.031 s | 0.068 s | **FAIL** |

## Query

```sql
SELECT toStartOfMonth(ChargePeriodStart) AS month, sum(EffectiveCost) AS total
FROM focus_billing
GROUP BY month
ORDER BY month
```
