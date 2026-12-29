# Sample query results

Run on 10,200,000 FOCUS rows in DuckDB.

## 1. Total cost by service

```sql
select ServiceName, round(sum(EffectiveCost), 2) as effective_cost
from focus
group by ServiceName
order by effective_cost desc;
```

| ServiceName | effective_cost |
|---|---|
| SQL Database | 1610250.29 |
| Virtual Machines | 1002794.59 |
| Storage | 537115.57 |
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
| southeastasia | 633444.05 |
| westus2 | 631557.7 |
| westeurope | 630090.06 |
| eastus | 627700.97 |
| centralindia | 627367.67 |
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
| 2026-11 | 337432.51 |
| 2026-12 | 2834820.59 |

## 4. Total cost by account

```sql
select SubAccountId, round(sum(EffectiveCost), 2) as effective_cost
from focus
group by SubAccountId
order by effective_cost desc;
```

| SubAccountId | effective_cost |
|---|---|
| 4b7608bf-bc24-53a5-a27a-5a6d9f8d283a | 1054415.07 |
| 6dcd0427-8b20-5df4-813c-036e8fae902a | 1048979.08 |
| af4758de-d758-52ed-9b4a-88fb09d2b2e3 | 1046766.3 |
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
| Databases | 1680583.88 | 1564832 |
| Compute | 1149619.62 | 6067909 |
| Storage | 565639.74 | 2567259 |
