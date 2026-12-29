{{ config(materialized='table') }}

select UsageDate, UserPlan, ActiveUsers
from read_parquet('../../data/analytics/dau.parquet')
