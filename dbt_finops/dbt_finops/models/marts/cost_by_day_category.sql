select
    ChargeDate,
    ProviderName,
    ServiceCategory,
    round(sum(EffectiveCost), 2) as effective_cost
from {{ ref('stg_focus') }}
group by ChargeDate, ProviderName, ServiceCategory
order by ChargeDate, ProviderName, ServiceCategory
