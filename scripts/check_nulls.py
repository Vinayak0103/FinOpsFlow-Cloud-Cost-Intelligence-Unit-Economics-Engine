
import duckdb
from pathlib import Path
import sys

# Get the main project directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Default AWS Parquet file
DEFAULT_FILE = (
    PROJECT_ROOT / "data" / "raw" / "aws" / "aws_cur_sample.parquet"
)

# Allow an optional file path from the command line
parquet_file = (
    Path(sys.argv[1]).resolve()
    if len(sys.argv) > 1
    else DEFAULT_FILE
)

# Check whether the Parquet file exists
if not parquet_file.is_file():
    print(f"ERROR: Parquet file not found: {parquet_file}")
    sys.exit(1)

# Create an in-memory DuckDB connection
con = duckdb.connect(database=":memory:")

try:
    # Load the Parquet file
    relation = con.read_parquet(str(parquet_file))
    relation.create_view("parquet_data")

    columns = relation.columns

    total_rows = con.execute(
        "SELECT COUNT(*) FROM parquet_data"
    ).fetchone()[0]

    print("\n========================================")
    print("       FINOPSFLOW DATA QUALITY CHECK")
    print("========================================")
    print(f"File Name     : {parquet_file.name}")
    print(f"Total Rows    : {total_rows}")
    print(f"Total Columns : {len(columns)}")

    print("\nCOLUMN-WISE MISSING VALUE REPORT")
    print("----------------------------------------")

    grand_total = 0

    for column in columns:
        col = '"' + column.replace('"', '""') + '"'

        query = f"""
            SELECT
                COUNT(*) FILTER (
                    WHERE {col} IS NULL
                ) AS null_count,

                COUNT(*) FILTER (
                    WHERE {col} IS NOT NULL
                    AND TRIM(CAST({col} AS VARCHAR)) = ''
                ) AS empty_count

            FROM parquet_data
        """

        null_count, empty_count = con.execute(query).fetchone()

        total_missing = null_count + empty_count
        grand_total += total_missing

        print(
            f"{column}: NULL={null_count}, "
            f"EMPTY={empty_count}, "
            f"TOTAL MISSING={total_missing}"
        )

    print("\n----------------------------------------")
    print(f"Total Missing Values: {grand_total}")
    print("========================================")
    print("Data quality analysis completed successfully.")

finally:
    con.close()
