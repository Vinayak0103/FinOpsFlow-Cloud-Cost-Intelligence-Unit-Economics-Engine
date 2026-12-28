"""Run sql/sample_queries.sql in DuckDB and save the results to docs/query_results.md.

Run:  python scripts/run_sample_queries.py
Reads the files listed in FOCUS_FILES (add the Azure file here when it is ready).
"""
import re
from pathlib import Path

import duckdb

FOCUS_FILES = ["data/focus/aws/aws_focus.parquet", "data/focus/azure/azure_focus.parquet"]
QUERY_FILE = Path("sql/sample_queries.sql")
RESULT_FILE = Path("docs/query_results.md")


def to_markdown(columns, rows):
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in rows:
        lines.append("| " + " | ".join(str(v) for v in row) + " |")
    return "\n".join(lines)


def main():
    con = duckdb.connect()
    files = ", ".join("'" + f + "'" for f in FOCUS_FILES)
    con.execute("create view focus as select * from read_parquet([" + files + "])")
    total = con.execute("select count(*) from focus").fetchone()[0]

    text = QUERY_FILE.read_text()
    parts = re.split(r"^-- name: (.*)$", text, flags=re.M)
    out = ["# Sample query results", "", f"Run on {total:,} FOCUS rows in DuckDB.", ""]
    for name, sql in zip(parts[1::2], parts[2::2]):
        sql = sql.strip()
        result = con.execute(sql)
        columns = [d[0] for d in result.description]
        out += [f"## {name}", "", "```sql", sql, "```", "", to_markdown(columns, result.fetchall()), ""]
        print(f"Ran: {name}")
    RESULT_FILE.write_text("\n".join(out))
    print(f"Saved {RESULT_FILE}")


if __name__ == "__main__":
    main()
