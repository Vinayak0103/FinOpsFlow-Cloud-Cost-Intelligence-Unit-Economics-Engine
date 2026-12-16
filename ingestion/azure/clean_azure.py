
from pathlib import Path
import pandas as pd

# Input and output directories
INPUT_DIR = Path("data/raw/azure")
OUTPUT_DIR = Path("data/processed/azure")
REJECTED_DIR = Path("data/rejected/azure")
REPORT_DIR = Path("docs")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
REJECTED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Columns that must have valid values
REQUIRED_COLUMNS = [
    "Date",
    "SubscriptionId",
    "ServiceName",
    "Quantity",
    "CostInBillingCurrency"
]

TEXT_COLUMNS = [
    "SubscriptionId",
    "SubscriptionName",
    "ResourceGroup",
    "ResourceName",
    "ResourceId",
    "ResourceLocation",
    "ServiceName",
    "MeterCategory",
    "MeterName",
    "UnitOfMeasure",
    "BillingCurrency",
    "ChargeType"
]

total_rows = 0
cleaned_rows = 0
rejected_rows = 0
negative_cost_rows = 0
missing_values_fixed = 0
invalid_dates = 0
invalid_numbers = 0

parquet_files = sorted(INPUT_DIR.glob("*.parquet"))

print(f"Found {len(parquet_files)} Parquet files")

for file_number, file_path in enumerate(parquet_files, start=1):

    df = pd.read_parquet(file_path)
    total_rows += len(df)

    # Check required columns exist
    missing_columns = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"{file_path.name} is missing columns: {missing_columns}"
        )

    # Convert date column
    original_dates = df["Date"].copy()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    invalid_date_mask = (
        original_dates.notna() & df["Date"].isna()
    )
    invalid_dates += int(invalid_date_mask.sum())

    # Convert numeric columns
    for column in ["Quantity", "CostInBillingCurrency"]:
        original_values = df[column].copy()

        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

        invalid_mask = (
            original_values.notna() & df[column].isna()
        )
        invalid_numbers += int(invalid_mask.sum())

    # Identify missing or invalid required values
    invalid_mask = df[REQUIRED_COLUMNS].isna().any(axis=1)

    # Save rejected rows separately instead of silently deleting them
    rejected = df.loc[invalid_mask].copy()

    if not rejected.empty:
        rejected.to_parquet(
            REJECTED_DIR / file_path.name,
            index=False
        )

    rejected_rows += len(rejected)

    # Keep valid rows
    clean_df = df.loc[~invalid_mask].copy()

    # Fill missing optional text fields
    for column in TEXT_COLUMNS:
        missing_count = clean_df[column].isna().sum()

        clean_df[column] = clean_df[column].fillna("Unknown")

        missing_values_fixed += int(missing_count)

    # Investigate negative costs; do not automatically delete them
    negative_cost_rows += int(
        (clean_df["CostInBillingCurrency"] < 0).sum()
    )

    # Save cleaned data separately
    clean_df.to_parquet(
        OUTPUT_DIR / file_path.name,
        index=False
    )

    cleaned_rows += len(clean_df)

    if file_number % 1000 == 0:
        print(f"Processed {file_number} files")

# Generate cleaning report
report = f"""# Azure Data Cleaning Report

## Summary

- Input Parquet files: {len(parquet_files)}
- Total input rows: {total_rows}
- Cleaned rows: {cleaned_rows}
- Rejected rows: {rejected_rows}

## Cleaning actions

- Missing optional text values filled with Unknown: {missing_values_fixed}
- Invalid dates detected: {invalid_dates}
- Invalid numeric values detected: {invalid_numbers}
- Negative costs identified for investigation: {negative_cost_rows}

## Output directories

- Cleaned data: data/processed/azure/
- Rejected records: data/rejected/azure/

## Negative cost handling

Negative costs were retained in the cleaned dataset.
They should be investigated because they may represent
credits or billing adjustments.
"""

report_path = REPORT_DIR / "azure_cleaning_report.md"
report_path.write_text(report, encoding="utf-8")

print("\nAzure cleaning completed!")
print(f"Total rows: {total_rows}")
print(f"Cleaned rows: {cleaned_rows}")
print(f"Rejected rows: {rejected_rows}")
print(f"Negative costs: {negative_cost_rows}")
print(f"Report saved to: {report_path}")
