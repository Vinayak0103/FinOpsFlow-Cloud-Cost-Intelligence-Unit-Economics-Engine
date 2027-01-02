# Dashboard guide
1. Build the tables: `cd dbt_finops/dbt_finops && dbt build --profiles-dir . && cd ../..`
2. Save the spikes: `python analytics/save_anomalies.py`
3. Start: `streamlit run dashboard/app.py`

Charts: daily cost (with provider filter), cost by category, daily active users,
cost per premium user, Sankey, waterfall and the cost spike table.
