with daily as (
    select ChargeDate, sum(effective_cost) as cost
    from {{ ref('cost_by_day') }}
    group by ChargeDate
)
select ChargeDate, cost,
    round(cost - lag(cost) over (order by ChargeDate), 2) as change
from daily
order by ChargeDate
