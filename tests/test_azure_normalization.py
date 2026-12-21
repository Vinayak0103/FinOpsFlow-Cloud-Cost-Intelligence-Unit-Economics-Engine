
from pathlib import Path
import pandas as pd

# Input folder containing normalized Azure data
DATA_DIR = Path("data/focus/azure")

# Expected columns
EXPECTED_COLUMNS = [
    "x_UsageDate",
    "SubAccountId",
    "SubAccountName",
    "x_ResourceGroup",
    "ResourceName",
    "ResourceId",
    "Region",
    "ServiceName",
    "x_MeterCategory",
    "x_MeterName",
    "x_Quantity",
    "x_UnitOfMeasure",
    "x_CostInBillingCurrency",
    "BillingCurrency",
    "ChargeCategory",
    "ServiceCategory"
]

# Expected service mapping
SERVICE_CATEGORY_MAPPING = {
    "Virtual Machines": "Compute",
    "Storage": "Storage",
    "SQL Database": "Database"
}


def test_azure_normalization():

    parquet_files = sorted(DATA_DIR.glob("*.parquet"))

    assert parquet_files, "No Parquet files found!"

    total_rows = 0

    for file_path in parquet_files:
        df = pd.read_parquet(file_path)

        # 1. Check required columns
        missing_columns = set(EXPECTED_COLUMNS) - set(df.columns)
        assert not missing_columns, (
            f"Missing columns in {file_path.name}: {missing_columns}"
        )

        # 2. Check missing values in required columns
        assert not df[EXPECTED_COLUMNS].isnull().any().any(), (
            f"Missing values found in {file_path.name}"
        )

        # 3. Check ServiceCategory mapping
        expected_categories = df["ServiceName"].map(
            SERVICE_CATEGORY_MAPPING
        )

        assert expected_categories.notna().all(), (
            f"Unmapped service found in {file_path.name}"
        )

        assert (
            df["ServiceCategory"].astype(str).values
            == expected_categories.values
        ).all(), f"Incorrect category mapping in {file_path.name}"

        # 4. Check date values
        pd.to_datetime(df["x_UsageDate"], errors="raise")

        # 5. Count records
        total_rows += len(df)

    # 6. Check total record count
    assert total_rows == 5_000_000, (
        f"Expected 5,000,000 rows, found {total_rows}"
    )

    print("Azure normalization audit checks passed!")
    print(f"Parquet files checked: {len(parquet_files)}")
    print(f"Total records checked: {total_rows}")


if __name__ == "__main__":
    test_azure_normalization()
