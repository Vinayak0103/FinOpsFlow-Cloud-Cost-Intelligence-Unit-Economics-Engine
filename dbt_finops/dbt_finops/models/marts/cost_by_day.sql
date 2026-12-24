select
    ChargeDate,
    ProviderName,
    round(sum(EffectiveCost), 2) as effective_cost,
    round(sum(BilledCost), 2) as billed_cost,
    count(*) as line_items
from {{ ref('stg_focus') }}
group by ChargeDate, ProviderName
order by ChargeDate, ProviderName
