# Sample query results

Run on 10,000,000 FOCUS rows in DuckDB.

## 1. Total cost by service

```sql
select ServiceName, round(sum(EffectiveCost), 2) as effective_cost
from focus
group by ServiceName
order by effective_cost desc;
```

| ServiceName | effective_cost |
|---|---|
| Amazon EC2 | 146825.03 |
| Amazon RDS | 70333.59 |
| Amazon S3 | 28524.17 |

## 2. Total cost by region

```sql
select RegionId, round(sum(EffectiveCost), 2) as effective_cost
from focus
group by RegionId
order by effective_cost desc;
```

| RegionId | effective_cost |
|---|---|
| us-east-1 | 81944.44 |
| ap-south-1 | 81887.28 |
| us-west-2 | 81851.08 |

## 3. Total cost by month

```sql
select strftime(ChargePeriodStart, '%Y-%m') as month, round(sum(EffectiveCost), 2) as effective_cost
from focus
group by month
order by month;
```

| month | effective_cost |
|---|---|
| 2026-01 | 22798.94 |
| 2026-02 | 20510.08 |
| 2026-03 | 22852.92 |
| 2026-04 | 22030.42 |
| 2026-05 | 22825.09 |
| 2026-06 | 22078.05 |
| 2026-07 | 22834.12 |
| 2026-08 | 22769.07 |
| 2026-09 | 22117.04 |
| 2026-10 | 22774.41 |
| 2026-11 | 22092.65 |

## 4. Total cost by account

```sql
select SubAccountId, round(sum(EffectiveCost), 2) as effective_cost
from focus
group by SubAccountId
order by effective_cost desc;
```

| SubAccountId | effective_cost |
|---|---|
| 222222222222 | 81969.32 |
| 333333333333 | 81877.24 |
| 111111111111 | 81836.23 |

## 5. Total cost by service category

```sql
select ServiceCategory, round(sum(EffectiveCost), 2) as effective_cost, count(*) as line_items
from focus
group by ServiceCategory
order by effective_cost desc;
```

| ServiceCategory | effective_cost | line_items |
|---|---|---|
| Compute | 146825.03 | 6001718 |
| Databases | 70333.59 | 1497959 |
| Storage | 28524.17 | 2500323 |
