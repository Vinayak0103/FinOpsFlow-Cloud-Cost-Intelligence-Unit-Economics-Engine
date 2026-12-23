"""Speed test: SUM(EffectiveCost) GROUP BY month must take under 1 second.

Run:  python olap/clickhouse/benchmark.py
Saves the proof to docs/benchmark_results.md
"""
import os
import statistics
import time
from datetime import datetime
from pathlib import Path

import clickhouse_connect

TABLE = "focus_billing"
QUERY = f"""
SELECT toStartOfMonth(ChargePeriodStart) AS month, sum(EffectiveCost) AS total
FROM {TABLE}
GROUP BY month
ORDER BY month
"""
RUNS = 10
LIMIT_SECONDS = 1.0
MIN_ROWS = 10_000_000
RESULT_FILE = Path("docs/benchmark_results.md")


def read_env():
    env = Path(".env")
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


def main():
    read_env()
    client = clickhouse_connect.get_client(
        host="localhost", port=8123, username="finops",
        password=os.environ["CLICKHOUSE_PASSWORD"],
    )
    rows = client.query(f"SELECT count() FROM {TABLE}").result_rows[0][0]
    print(f"{TABLE} has {rows} rows")

    client.query(QUERY)  # warm-up run, not counted
    times = []
    for i in range(RUNS):
        start = time.perf_counter()
        result = client.query(QUERY)
        times.append(time.perf_counter() - start)
        print(f"Run {i + 1}: {times[-1]:.3f} s ({len(result.result_rows)} months)")

    slowest, fastest, average = max(times), min(times), statistics.mean(times)
    passed = slowest < LIMIT_SECONDS and rows >= MIN_ROWS
    verdict = "PASS" if passed else "FAIL"
    print(f"\nfastest {fastest:.3f} s | average {average:.3f} s | slowest {slowest:.3f} s -> {verdict}")

    lines = [
        "# ClickHouse benchmark", "",
        f"- Date: {datetime.now():%Y-%m-%d %H:%M}",
        f"- Table: `{TABLE}` with {rows:,} rows",
        f"- Query: `SUM(EffectiveCost) GROUP BY month` ({RUNS} timed runs after 1 warm-up)",
        f"- Target: every run under {LIMIT_SECONDS:.0f} second and at least {MIN_ROWS:,} rows", "",
        "| Fastest | Average | Slowest | Result |", "|---|---|---|---|",
        f"| {fastest:.3f} s | {average:.3f} s | {slowest:.3f} s | **{verdict}** |", "",
        "## Query", "", "```sql", QUERY.strip(), "```",
    ]
    RESULT_FILE.parent.mkdir(exist_ok=True)
    RESULT_FILE.write_text("\n".join(lines) + "\n")
    print(f"Saved {RESULT_FILE}")


if __name__ == "__main__":
    main()
