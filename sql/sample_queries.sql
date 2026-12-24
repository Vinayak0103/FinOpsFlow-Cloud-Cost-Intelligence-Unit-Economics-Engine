-- Sample queries on the FOCUS data. The table name is "focus".
-- Each query starts with a "-- name:" line. Run all of them: python scripts/run_sample_queries.py

-- name: 1. Total cost by service
select ServiceName, round(sum(EffectiveCost), 2) as effective_cost
from focus
group by ServiceName
order by effective_cost desc;

-- name: 2. Total cost by region
select RegionId, round(sum(EffectiveCost), 2) as effective_cost
from focus
group by RegionId
order by effective_cost desc;

-- name: 3. Total cost by month
select strftime(ChargePeriodStart, '%Y-%m') as month, round(sum(EffectiveCost), 2) as effective_cost
from focus
group by month
order by month;

-- name: 4. Total cost by account
select SubAccountId, round(sum(EffectiveCost), 2) as effective_cost
from focus
group by SubAccountId
order by effective_cost desc;

-- name: 5. Total cost by service category
select ServiceCategory, round(sum(EffectiveCost), 2) as effective_cost, count(*) as line_items
from focus
group by ServiceCategory
order by effective_cost desc;
