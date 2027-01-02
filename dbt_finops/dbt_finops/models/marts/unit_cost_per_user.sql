select
    c.ChargeDate,
    sum(c.effective_cost) as total_cost,
    d.ActiveUsers as premium_users,
    round(sum(c.effective_cost) / nullif(d.ActiveUsers, 0), 4) as cost_per_premium_user
from {{ ref('cost_by_day') }} c
join {{ ref('stg_dau') }} d
  on d.ActivityDate = c.ChargeDate and d.UserPlan = 'premium'
group by c.ChargeDate, d.ActiveUsers
order by c.ChargeDate
