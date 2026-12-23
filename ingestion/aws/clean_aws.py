"""Clean the raw AWS Parquet file and write a cleaning report.

Rules (same for everyone):
  cost empty -> 0 | date empty or invalid -> drop row | account/service/region empty -> "unknown"
  negative cost (not a Credit) -> 0
Run:  python ingestion/aws/clean_aws.py
"""
from collections import Counter
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

RAW = Path("data/raw/aws/aws_cur.parquet")
CLEAN = Path("data/clean/aws/aws_cur_clean.parquet")
REPORT = Path("docs/aws_cleaning_report.md")

TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
DATE_COLS = ["lineItem/UsageStartDate", "lineItem/UsageEndDate"]
COST_COLS = ["lineItem/UnblendedCost", "lineItem/NetUnblendedCost"]  # BilledCost, EffectiveCost
UNKNOWN_COLS = ["bill/PayerAccountId", "lineItem/UsageAccountId", "lineItem/ProductCode",
                "product/ProductName", "product/regionCode"]


def clean_batch(df, stats):
    stats["rows_in"] += len(df)
    for col in df.columns:
        stats["nulls_before"][col] += int(df[col].isna().sum())

    # Dates: parse, drop rows where a date is empty or invalid
    for col in DATE_COLS:
        df[col] = pd.to_datetime(df[col], format=TIME_FORMAT, errors="coerce")
    bad_dates = df[DATE_COLS].isna().any(axis=1)
    stats["dropped_bad_date"] += int(bad_dates.sum())
    df = df[~bad_dates].copy()

    # Costs: empty -> 0, negative (not a credit) -> 0
    is_credit = df["lineItem/LineItemType"] == "Credit"
    for col in COST_COLS:
        empty = df[col].isna()
        stats["cost_filled_zero"] += int(empty.sum())
        df[col] = df[col].fillna(0.0)
        negative = (df[col] < 0) & ~is_credit
        stats["negative_set_zero"] += int(negative.sum())
        df.loc[negative, col] = 0.0

    # IDs, service, region: empty -> "unknown"
    for col in UNKNOWN_COLS:
        empty = df[col].isna() | (df[col] == "")
        stats["unknown_filled"] += int(empty.sum())
        df.loc[empty, col] = "unknown"

    stats["rows_out"] += len(df)
    for col in df.columns:
        stats["nulls_after"][col] += int(df[col].isna().sum())
    return df


def main():
    stats = {"rows_in": 0, "rows_out": 0, "dropped_bad_date": 0, "cost_filled_zero": 0,
             "negative_set_zero": 0, "unknown_filled": 0,
             "nulls_before": Counter(), "nulls_after": Counter()}

    pf = pq.ParquetFile(RAW)
    fields = []
    for f in pf.schema_arrow:
        fields.append(pa.field(f.name, pa.timestamp("ms") if f.name in DATE_COLS else f.type))
    schema = pa.schema(fields)

    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    with pq.ParquetWriter(CLEAN, schema) as writer:
        for batch in pf.iter_batches(batch_size=500_000):
            df = clean_batch(batch.to_pandas(), stats)
            table = pa.Table.from_pandas(df, preserve_index=False).select(schema.names)
            writer.write_table(table.cast(schema))
            print(f"Cleaned {stats['rows_out']} rows")

    lines = [
        "# AWS cleaning report", "",
        f"- Rows read: {stats['rows_in']}",
        f"- Rows written: {stats['rows_out']}",
        f"- Rows dropped (empty or invalid date): {stats['dropped_bad_date']}",
        f"- Empty cost values set to 0 (both cost columns counted): {stats['cost_filled_zero']}",
        f"- Negative cost values set to 0 (both cost columns counted): {stats['negative_set_zero']}",
        f"- Empty IDs, services or regions set to \"unknown\": {stats['unknown_filled']}",
        "", "## Empty values per column", "",
        "| Column | Before | After |", "|---|---|---|",
    ]
    for col in schema.names:
        lines.append(f"| {col} | {stats['nulls_before'][col]} | {stats['nulls_after'][col]} |")
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n")
    print(f"Saved {CLEAN} and {REPORT}")


if __name__ == "__main__":
    main()
