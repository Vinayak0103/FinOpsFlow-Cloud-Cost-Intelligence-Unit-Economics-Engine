"""Compare two FOCUS Parquet files (for example AWS vs Azure).

Example:
  python focus/compare_schemas.py data/focus/aws/aws_focus_sample.parquet data/focus/azure/<file>.parquet
"""
import sys

import pyarrow.parquet as pq

EXPECTED = [
    "ProviderName", "BillingAccountId", "SubAccountId", "ChargePeriodStart",
    "ChargePeriodEnd", "ServiceCategory", "ServiceName", "RegionId", "ResourceId",
    "ChargeCategory", "ConsumedQuantity", "BilledCost", "EffectiveCost", "ListCost",
]
ALLOWED_CATEGORIES = {"Compute", "Storage", "Databases", "Networking", "Other"}


def describe(path):
    f = pq.ParquetFile(path)
    schema = {name: str(field.type) for name, field in zip(f.schema_arrow.names, f.schema_arrow)}
    table = pq.read_table(path, columns=[c for c in ("ProviderName", "ServiceCategory", "ServiceName") if c in schema])
    values = {c: sorted(set(table[c].to_pylist())) for c in table.column_names}
    return schema, values


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: python focus/compare_schemas.py FILE_A FILE_B")
    a_path, b_path = sys.argv[1], sys.argv[2]
    a, a_values = describe(a_path)
    b, b_values = describe(b_path)
    problems = 0

    for label, schema in ((a_path, a), (b_path, b)):
        missing = [c for c in EXPECTED if c not in schema]
        extra = [c for c in schema if c not in EXPECTED]
        if missing:
            print(f"MISSING in {label}: {missing}")
            problems += 1
        if extra:
            print(f"EXTRA in {label}: {extra}")
            problems += 1
    if list(a) != list(b):
        print("Column ORDER differs between the two files")
        problems += 1
    for col in EXPECTED:
        if col in a and col in b and a[col] != b[col]:
            print(f"TYPE differs for {col}: {a[col]} vs {b[col]}")
            problems += 1
    for label, values in ((a_path, a_values), (b_path, b_values)):
        bad = [c for c in values.get("ServiceCategory", []) if c not in ALLOWED_CATEGORIES]
        if bad:
            print(f"Unknown ServiceCategory in {label}: {bad}")
            problems += 1
        print(f"{label}: ProviderName={values.get('ProviderName')} ServiceCategory={values.get('ServiceCategory')}")

    print("OK: both files match the shared FOCUS schema" if problems == 0 else f"{problems} problem(s) found")


if __name__ == "__main__":
    main()
