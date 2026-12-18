"""Convert the cleaned AWS data to the shared FOCUS columns.

Examples:
  python focus/aws_mapping.py --rows 1000 --out data/focus/aws/aws_focus_sample.parquet --csv
  python focus/aws_mapping.py --out data/focus/aws/aws_focus.parquet
"""
import argparse
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

SOURCE = "data/clean/aws/aws_cur_clean.parquet"

FOCUS_COLUMNS = [
    "ProviderName", "BillingAccountId", "SubAccountId", "ChargePeriodStart",
    "ChargePeriodEnd", "ServiceCategory", "ServiceName", "RegionId", "ResourceId",
    "ChargeCategory", "ConsumedQuantity", "BilledCost", "EffectiveCost", "ListCost",
]

# AWS ProductCode -> (FOCUS ServiceName, FOCUS ServiceCategory)
SERVICES = {
    "AmazonEC2": ("Amazon EC2", "Compute"),
    "AmazonS3": ("Amazon S3", "Storage"),
    "AmazonRDS": ("Amazon RDS", "Databases"),
}
SCHEMA = pa.schema(
    [(c, pa.timestamp("ms") if c.startswith("ChargePeriod")
      else pa.float64() if c in ("ConsumedQuantity", "BilledCost", "EffectiveCost", "ListCost")
      else pa.string()) for c in FOCUS_COLUMNS]
)
CHARGE_CATEGORIES = {"Usage": "Usage", "Tax": "Tax", "Credit": "Credit"}  # anything else -> Purchase


def to_focus(df):
    out = pd.DataFrame(index=df.index)
    out["ProviderName"] = "AWS"
    out["BillingAccountId"] = df["bill/PayerAccountId"]
    out["SubAccountId"] = df["lineItem/UsageAccountId"]
    out["ChargePeriodStart"] = df["lineItem/UsageStartDate"]
    out["ChargePeriodEnd"] = df["lineItem/UsageEndDate"]
    out["ServiceCategory"] = df["lineItem/ProductCode"].map(lambda c: SERVICES.get(c, ("", "Other"))[1])
    out["ServiceName"] = df["lineItem/ProductCode"].map(lambda c: SERVICES.get(c, (None, ""))[0])
    out["ServiceName"] = out["ServiceName"].fillna(df["product/ProductName"])
    out["RegionId"] = df["product/regionCode"]
    out["ResourceId"] = df["lineItem/ResourceId"]
    out["ChargeCategory"] = df["lineItem/LineItemType"].map(CHARGE_CATEGORIES).fillna("Purchase")
    out["ConsumedQuantity"] = df["lineItem/UsageAmount"].astype("float64")
    out["BilledCost"] = df["lineItem/UnblendedCost"].astype("float64")
    out["EffectiveCost"] = df["lineItem/NetUnblendedCost"].astype("float64")
    out["ListCost"] = df["pricing/publicOnDemandCost"].astype("float64")
    return out[FOCUS_COLUMNS]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default=SOURCE)
    parser.add_argument("--out", default="data/focus/aws/aws_focus.parquet")
    parser.add_argument("--rows", type=int, default=0, help="max rows, 0 = all")
    parser.add_argument("--csv", action="store_true", help="also write a CSV copy")
    args = parser.parse_args()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pf = pq.ParquetFile(args.source)

    writer, written, frames = None, 0, []
    for batch in pf.iter_batches(batch_size=500_000):
        if args.rows and written + batch.num_rows > args.rows:
            batch = batch.slice(0, args.rows - written)
        focus = to_focus(batch.to_pandas())
        table = pa.Table.from_pandas(focus, preserve_index=False).cast(SCHEMA)
        if writer is None:
            writer = pq.ParquetWriter(out_path, SCHEMA)
        writer.write_table(table)
        if args.csv:
            frames.append(focus)
        written += batch.num_rows
        print(f"Mapped {written} rows")
        if args.rows and written >= args.rows:
            break
    writer.close()

    if args.csv:
        csv_path = out_path.with_suffix(".csv")
        pd.concat(frames).to_csv(csv_path, index=False)
        print(f"Saved {csv_path}")
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
