-- Reads the FOCUS Parquet files listed in dbt_project.yml (var focus_files).
select
    ProviderName,
    BillingAccountId,
    SubAccountId,
    ChargePeriodStart,
    ChargePeriodEnd,
    cast(ChargePeriodStart as date) as ChargeDate,
    ServiceCategory,
    ServiceName,
    RegionId,
    ResourceId,
    ChargeCategory,
    ConsumedQuantity,
    BilledCost,
    EffectiveCost,
    ListCost
from read_parquet([
    {% for f in var('focus_files') %}'{{ f }}'{% if not loop.last %}, {% endif %}{% endfor %}
])
