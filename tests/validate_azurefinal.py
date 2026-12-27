
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "focus" / "azure_final"

EXPECTED_COLUMNS = [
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

EXPECTED_SCHEMA = pa.schema([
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

ALLOWED_CATEGORIES = {
    "Compute",
    "Storage",
    "Databases",
    "Networking",
    "Other",
}


def main():
    files = sorted(DATA_DIR.rglob("*.parquet"))

    if not files:
        raise FileNotFoundError(
            f"No Parquet files found in {DATA_DIR}"
        )

    total_rows = 0
    total_nulls = 0
    total_empty = 0
    categories = set()

    for file in files:
        table = pq.read_table(file)

        if table.column_names != EXPECTED_COLUMNS:
            raise ValueError(
                f"Incorrect column names/order in {file.name}"
            )

        if not table.schema.equals(EXPECTED_SCHEMA):
            raise ValueError(
                f"Incorrect data types in {file.name}\n"
                f"Actual schema:\n{table.schema}"
            )

        total_rows += table.num_rows
        total_nulls += sum(
            table.column(name).null_count
            for name in EXPECTED_COLUMNS
        )

        for name in EXPECTED_COLUMNS:
            if pa.types.is_string(EXPECTED_SCHEMA.field(name).type):
                empty_count = (
                    table.column(name)
                    .fill_null("")
                    .to_pylist()
                )
                total_empty += sum(
                    1 for value in empty_count
                    if not value.strip()
                )

        categories.update(
            table.column("ServiceCategory")
            .drop_null()
            .to_pylist()
        )

        start = table.column("ChargePeriodStart").to_pylist()
        end = table.column("ChargePeriodEnd").to_pylist()

        for start_date, end_date in zip(start, end):
            if (end_date - start_date).days != 1:
                raise ValueError(
                    f"Incorrect charge period in {file.name}"
                )

    unexpected = categories - ALLOWED_CATEGORIES

    if unexpected:
        raise ValueError(
            f"Unexpected service categories: {unexpected}"
        )

    if total_nulls != 0:
        raise ValueError(f"NULL values found: {total_nulls}")

    if total_empty != 0:
        raise ValueError(
            f"Empty-string values found: {total_empty}"
        )

    print("\nAzure final dataset validation PASSED")
    print(f"Parquet files: {len(files):,}")
    print(f"Total records: {total_rows:,}")
    print(f"Columns: {len(EXPECTED_COLUMNS)}")
    print(f"NULL values: {total_nulls}")
    print(f"Empty strings: {total_empty}")
    print(f"Service categories: {sorted(categories)}")


if __name__ == "__main__":
    main()
