"""A 40% jump in cost must raise cost per premium user by 40%."""
import re
from pathlib import Path

import duckdb

SQL = Path("dbt_finops/dbt_finops/models/marts/unit_cost_per_user.sql").read_text()


def test_forty_percent_jump():
    con = duckdb.connect()
    con.execute("create table cost_by_day(ChargeDate date, effective_cost double)")
    con.execute("create table stg_dau(ActivityDate date, UserPlan varchar, ActiveUsers int)")
    con.execute("insert into cost_by_day values ('2026-01-01', 1000), ('2026-01-02', 1400)")
    con.execute("insert into stg_dau values ('2026-01-01', 'premium', 100), ('2026-01-02', 'premium', 100)")
    query = re.sub(r"\{\{ ref\('(\w+)'\) \}\}", r"\1", SQL)
    first, second = [row[3] for row in con.execute(query).fetchall()]
    assert round(second / first, 2) == 1.4
