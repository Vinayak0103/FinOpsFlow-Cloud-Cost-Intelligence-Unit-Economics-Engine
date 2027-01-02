"""Save the detected cost spikes as the table "anomalies" in DuckDB."""
import duckdb

from detect_anomalies import find_spikes, focus_files, load_daily_costs

work = duckdb.connect()
load_daily_costs(work, focus_files())
rows = find_spikes(work)

db = duckdb.connect("data/finops.duckdb")
db.execute("create or replace table anomalies(charge_date date, provider varchar, "
           "service varchar, cost double, average double, z_score double)")
if rows:
    db.executemany("insert into anomalies values (?, ?, ?, ?, ?, ?)", rows)
print(f"Saved {len(rows)} spikes")
