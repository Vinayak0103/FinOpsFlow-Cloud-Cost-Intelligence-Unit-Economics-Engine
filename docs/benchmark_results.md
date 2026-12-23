# ClickHouse benchmark

- Date: 2026-12-22 15:12
- Table: `focus_billing` with 10,000,000 rows
- Query: `SUM(EffectiveCost) GROUP BY month` (10 timed runs after 1 warm-up)
- Target: every run under 1 second and at least 10,000,000 rows

| Fastest | Average | Slowest | Result |
|---|---|---|---|
| 0.043 s | 0.059 s | 0.080 s | **PASS** |

## Query

```sql
SELECT toStartOfMonth(ChargePeriodStart) AS month, sum(EffectiveCost) AS total
FROM focus_billing
GROUP BY month
ORDER BY month
```
