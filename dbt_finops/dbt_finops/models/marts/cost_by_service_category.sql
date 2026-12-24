select
    ProviderName,
    ServiceCategory,
    ServiceName,
    round(sum(EffectiveCost), 2) as effective_cost,
    round(sum(BilledCost), 2) as billed_cost,
    count(*) as line_items
from {{ ref('stg_focus') }}
group by ProviderName, ServiceCategory, ServiceName
order by effective_cost desc
