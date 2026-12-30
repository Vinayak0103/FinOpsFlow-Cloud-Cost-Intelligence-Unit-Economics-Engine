"""Flag daily cost spikes per service using a rolling average and z-score.

A day is a spike when its cost is far above the previous 14 days:
  * z-score of at least 3, and
  * at least 20% above the rolling average (ignores tiny, noisy changes).

Run:   python analytics/detect_anomalies.py
Test:  python analytics/detect_anomalies.py --inject 1.4
"""
import argparse
from pathlib import Path

import duckdb

WINDOW_DAYS = 14
MIN_Z_SCORE = 3.0
MIN_RATIO = 1.2
RESULT_FILE = Path("docs/anomaly_results.md")


def focus_files():
    """Return the full FOCUS Parquet files, leaving out the small samples."""
    files = sorted(Path("data/focus").glob("*/*.parquet"))
    return [str(f) for f in files if "sample" not in f.name]


def load_daily_costs(con, files):
    """Create the table daily_cost: one row per day, provider and service."""
    file_list = ", ".join("'" + f + "'" for f in files)
    con.execute(f"""
        create table daily_cost as
        select
            cast(ChargePeriodStart as date) as charge_date,
            ProviderName as provider,
            ServiceName as service,
            sum(EffectiveCost) as cost
        from read_parquet([{file_list}])
        group by all
    """)


def inject_spike(con, factor):
    """Multiply the last day of one service, to check that it gets flagged."""
    provider, service, day = con.execute("""
        select provider, service, max(charge_date)
        from daily_cost
        group by provider, service
        order by sum(cost) desc
        limit 1
    """).fetchone()
    con.execute(
        "update daily_cost set cost = cost * ? "
        "where provider = ? and service = ? and charge_date = ?",
        [factor, provider, service, day],
    )
    print(f"Injected x{factor} into {provider} / {service} on {day}")


def find_spikes(con):
    """Compare every day with the days before it for the same service."""
    return con.execute(f"""
        with history as (
            select *,
                avg(cost) over w as average,
                stddev_samp(cost) over w as spread,
                count(*) over w as days_seen
            from daily_cost
            window w as (
                partition by provider, service
                order by charge_date
                rows between {WINDOW_DAYS} preceding and 1 preceding
            )
        )
        select charge_date, provider, service,
            round(cost, 2), round(average, 2),
            round((cost - average) / spread, 1) as z_score
        from history
        where days_seen = {WINDOW_DAYS}
          and spread > 0
          and (cost - average) / spread >= {MIN_Z_SCORE}
          and cost >= average * {MIN_RATIO}
        order by charge_date, provider, service
    """).fetchall()


def save_report(rows, files):
    """Write the spikes to a Markdown table."""
    lines = [
        "# Cost spike results",
        "",
        f"Files checked: {', '.join(files)}",
        f"Rule: z-score >= {MIN_Z_SCORE} and cost >= {MIN_RATIO} x the "
        f"{WINDOW_DAYS}-day average.",
        f"Spikes found: {len(rows)}",
        "",
        "| Date | Provider | Service | Cost | Average | Z-score |",
        "|---|---|---|---|---|---|",
    ]
    lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in rows]
    RESULT_FILE.parent.mkdir(exist_ok=True)
    RESULT_FILE.write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Detect daily cost spikes.")
    parser.add_argument("--inject", type=float, help="test factor, e.g. 1.4")
    args = parser.parse_args()

    files = focus_files()
    if not files:
        raise SystemExit("No FOCUS files found in data/focus/")

    con = duckdb.connect()
    load_daily_costs(con, files)
    if args.inject:
        inject_spike(con, args.inject)

    rows = find_spikes(con)
    for row in rows[-10:]:
        print(*row, sep=" | ")
    print(f"Spikes found: {len(rows)}")

    if not args.inject:
        save_report(rows, files)
        print(f"Saved {RESULT_FILE}")


if __name__ == "__main__":
    main()
