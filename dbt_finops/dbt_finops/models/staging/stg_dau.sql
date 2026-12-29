-- Daily active users per plan, made by analytics/generate_dau.py
select ActivityDate, UserPlan, ActiveUsers
from read_parquet('../../data/raw/dau/dau.parquet')
