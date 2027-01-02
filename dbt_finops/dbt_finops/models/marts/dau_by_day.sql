select ActivityDate, UserPlan, ActiveUsers
from {{ ref('stg_dau') }}
