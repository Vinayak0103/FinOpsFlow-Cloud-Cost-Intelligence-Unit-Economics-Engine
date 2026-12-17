
from pathlib import Path
import pandas as pd

# Project directories
INPUT_DIR = Path("data/processed/azure")
OUTPUT_DIR = Path("data/processed/focus")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Azure-to-FOCUS preliminary column mapping
COLUMN_MAPPING = {
    "Date": "x_UsageDate",
    "SubscriptionId": "SubAccountId",
    "SubscriptionName": "SubAccountName",
    "ResourceGroup": "x_ResourceGroup",
    "ResourceName": "ResourceName",
    "ResourceId": "ResourceId",
    "ResourceLocation": "Region",
    "ServiceName": "ServiceName",
    "MeterCategory": "x_MeterCategory",
    "MeterName": "x_MeterName",
    "Quantity": "x_Quantity",
    "UnitOfMeasure": "x_UnitOfMeasure",
    "CostInBillingCurrency": "x_CostInBillingCurrency",
    "BillingCurrency": "BillingCurrency",
    "ChargeType": "ChargeCategory"
}

REQUIRED_COLUMNS = list(COLUMN_MAPPING.keys())

def standardize_files():

    parquet_files = sorted(INPUT_DIR.glob("*.parquet"))

    if not parquet_files:
        raise FileNotFoundError(
            f"No Parquet files found in {INPUT_DIR}"
        )

    total_rows = 0

    print(f"Found {len(parquet_files)} Parquet files.")

    for index, file_path in enumerate(parquet_files, start=1):

        # Read one file at a time
        df = pd.read_parquet(file_path)

        # Check required columns
        missing = set(REQUIRED_COLUMNS) - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing columns in {file_path.name}: {missing}"
            )

        # Rename columns
        df = df.rename(columns=COLUMN_MAPPING)

        # Save standardized output
        output_path = OUTPUT_DIR / file_path.name
        df.to_parquet(output_path, index=False)

        total_rows += len(df)

        if index % 1000 == 0:
            print(
                f"Processed {index}/{len(parquet_files)} files"
            )

    print("\nFOCUS standardization completed!")
    print(f"Files processed: {len(parquet_files)}")
    print(f"Total records: {total_rows}")
    print(f"Output directory: {OUTPUT_DIR}")


if __name__ == "__main__":
    standardize_files()
