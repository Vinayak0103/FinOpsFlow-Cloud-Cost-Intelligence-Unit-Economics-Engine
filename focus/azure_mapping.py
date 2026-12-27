
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

SOURCE_DIR = PROJECT_ROOT / "data" / "focus" / "azure"
OUTPUT_DIR = PROJECT_ROOT / "data" / "focus" / "azure_final"


# Required Azure source columns
REQUIRED_COLUMNS = [
    "SubAccountId",
    "x_UsageDate",
    "ServiceCategory",
    "ServiceName",
    "Region",
    "ResourceId",
    "ChargeCategory",
    "x_Quantity",
    "x_CostInBillingCurrency",
]


# Final shared FOCUS column order
FOCUS_COLUMNS = [
    "ProviderName",
    "BillingAccountId",
    "SubAccountId",
    "ChargePeriodStart",
    "ChargePeriodEnd",
    "ServiceCategory",
    "ServiceName",
    "RegionId",
    "ResourceId",
    "ChargeCategory",
    "ConsumedQuantity",
    "BilledCost",
    "EffectiveCost",
    "ListCost",
]


# Target data types
FOCUS_SCHEMA = pa.schema([
    ("ProviderName", pa.string()),
    ("BillingAccountId", pa.string()),
    ("SubAccountId", pa.string()),
    ("ChargePeriodStart", pa.timestamp("ms")),
    ("ChargePeriodEnd", pa.timestamp("ms")),
    ("ServiceCategory", pa.string()),
    ("ServiceName", pa.string()),
    ("RegionId", pa.string()),
    ("ResourceId", pa.string()),
    ("ChargeCategory", pa.string()),
    ("ConsumedQuantity", pa.float64()),
    ("BilledCost", pa.float64()),
    ("EffectiveCost", pa.float64()),
    ("ListCost", pa.float64()),
])


CATEGORY_MAPPING = {
    "Compute": "Compute",
    "Database": "Databases",
    "Storage": "Storage",
}


def transform_file(source_file, output_file):
    """Transform one Azure Parquet file into the shared FOCUS schema."""

    source = pd.read_parquet(source_file, engine="pyarrow")

    missing = [
        column for column in REQUIRED_COLUMNS
        if column not in source.columns
    ]

    if missing:
        raise ValueError(
            f"Missing source columns in {source_file.name}: {missing}"
        )

    # Convert the daily usage date into a timestamp.
    usage_date = pd.to_datetime(
        source["x_UsageDate"],
        errors="raise"
    ).dt.normalize()

    # Map the Azure service categories.
    categories = source["ServiceCategory"].astype("string")

    unknown_categories = set(categories.dropna().unique()) - set(
        CATEGORY_MAPPING
    )

    if unknown_categories:
        raise ValueError(
            f"Unexpected ServiceCategory values: {unknown_categories}"
        )

    mapped_categories = categories.map(CATEGORY_MAPPING)

    # Convert source costs and quantities into numeric values.
    quantity = pd.to_numeric(
        source["x_Quantity"], errors="raise"
    ).astype("float64")

    billed_cost = pd.to_numeric(
        source["x_CostInBillingCurrency"], errors="raise"
    ).astype("float64")

    # Construct the final 14-column dataset.
    final = pd.DataFrame({
        "ProviderName": "Microsoft",

        # Project convention: SubscriptionId is used for both IDs.
        "BillingAccountId": source["SubAccountId"].astype("string"),
        "SubAccountId": source["SubAccountId"].astype("string"),

        "ChargePeriodStart": usage_date,
        "ChargePeriodEnd": usage_date + pd.Timedelta(days=1),

        "ServiceCategory": mapped_categories,
        "ServiceName": source["ServiceName"].astype("string"),
        "RegionId": source["Region"].astype("string"),
        "ResourceId": source["ResourceId"].astype("string"),
        "ChargeCategory": source["ChargeCategory"].astype("string"),

        "ConsumedQuantity": quantity,
        "BilledCost": billed_cost,

        # Assumption: no separate discount/list-price data is available.
        "EffectiveCost": billed_cost,
        "ListCost": billed_cost,
    })

    # Enforce the required column order.
    final = final[FOCUS_COLUMNS]

    # Reject missing values before writing.
    if final.isna().any().any():
        missing_counts = final.isna().sum()
        raise ValueError(
            f"Missing values found:\n{missing_counts[missing_counts > 0]}"
        )

    # Reject empty strings in text columns.
    text_columns = [
        field.name for field in FOCUS_SCHEMA
        if pa.types.is_string(field.type)
    ]

    for column in text_columns:
        if final[column].str.strip().eq("").any():
            raise ValueError(
                f"Empty string found in column: {column}"
            )

    # Convert to the exact shared Arrow schema.
    table = pa.Table.from_pandas(
        final,
        schema=FOCUS_SCHEMA,
        preserve_index=False,
        safe=True,
    )

    output_file.parent.mkdir(parents=True, exist_ok=True)

    pq.write_table(
        table,
        output_file,
        compression="snappy",
    )

    return len(final)


def main():
    if not SOURCE_DIR.exists():
        raise FileNotFoundError(
            f"Azure source directory not found: {SOURCE_DIR}"
        )

    if OUTPUT_DIR.exists() and any(OUTPUT_DIR.rglob("*.parquet")):
        raise FileExistsError(
            f"Output already contains Parquet files: {OUTPUT_DIR}\n"
            "Move or rename the old output folder before running again."
        )

    source_files = sorted(SOURCE_DIR.rglob("*.parquet"))

    if not source_files:
        raise FileNotFoundError(
            f"No Parquet files found in {SOURCE_DIR}"
        )

    total_rows = 0

    print(f"Found {len(source_files):,} Azure Parquet files.")

    for index, source_file in enumerate(source_files, start=1):
        relative_path = source_file.relative_to(SOURCE_DIR)
        output_file = OUTPUT_DIR / relative_path

        rows = transform_file(source_file, output_file)
        total_rows += rows

        if index % 1000 == 0 or index == len(source_files):
            print(
                f"Processed {index:,}/{len(source_files):,} files"
            )

    print("\nAzure FOCUS transformation completed.")
    print(f"Files processed: {len(source_files):,}")
    print(f"Total rows: {total_rows:,}")
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Output columns: {FOCUS_COLUMNS}")


if __name__ == "__main__":
    main()
