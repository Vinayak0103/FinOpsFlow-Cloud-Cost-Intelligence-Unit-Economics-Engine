
from pathlib import Path
import pyarrow.parquet as pq
import pyarrow.compute as pc
from datetime import timedelta

folder = Path("data/focus/azure")
files = sorted(folder.glob("*.parquet"))

if not files:
    print("ERROR: No Parquet files found in", folder)
    raise SystemExit

print("PARQUET FILES:", len(files))

first = pq.ParquetFile(files[0])

print("\nSOURCE COLUMNS AND DATA TYPES:")
for field in first.schema_arrow:
    print(f"{field.name}: {field.type}")

null_counts = {}
total_rows = 0
categories = set()

print("\nChecking all files...")

for file in files:
    table = pq.read_table(file)
    total_rows += table.num_rows

    for column in table.column_names:
        null_counts[column] = (
            null_counts.get(column, 0) + table[column].null_count
        )

    if "ServiceCategory" in table.column_names:
        categories.update(
            value
            for value in table["ServiceCategory"].unique().to_pylist()
            if value is not None
        )

print("\nTOTAL ROWS:", total_rows)

print("\nMISSING VALUES:")
for column, count in null_counts.items():
    print(f"{column}: {count}")

print("\nSERVICE CATEGORIES:")
print(sorted(categories))

date_values = pq.read_table(
    files[0], columns=["x_UsageDate"]
)["x_UsageDate"]

print("\nDATE SAMPLE:")
print(date_values.slice(0, 5).to_pylist())

print("\nFIRST DATE:", pc.min(date_values).as_py())
print("LAST DATE:", pc.max(date_values).as_py())


all_dates = set()

print("\nChecking date coverage across all files...")

for file in files:
    table = pq.read_table(file, columns=["x_UsageDate"])

    for value in table["x_UsageDate"].to_pylist():
        all_dates.add(value.date())

first_date = min(all_dates)
last_date = max(all_dates)

expected_dates = {
    first_date + timedelta(days=i)
    for i in range((last_date - first_date).days + 1)
}

missing_dates = sorted(expected_dates - all_dates)

print("\nUNIQUE USAGE DATES:", len(all_dates))
print("FIRST DATE:", first_date)
print("LAST DATE:", last_date)
print("MISSING CALENDAR DATES:", missing_dates)
