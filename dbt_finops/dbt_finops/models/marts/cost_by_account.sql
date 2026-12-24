select
    ProviderName,
    SubAccountId,
    round(sum(EffectiveCost), 2) as effective_cost,
    round(sum(BilledCost), 2) as billed_cost,
    count(*) as line_items
from {{ ref('stg_focus') }}
group by ProviderName, SubAccountId
order by effective_cost desc
