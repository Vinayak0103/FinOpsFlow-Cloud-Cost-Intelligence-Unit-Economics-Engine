
import duckdb
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Database location
DB_PATH = PROJECT_ROOT / "finops.duckdb"

# AWS Parquet file
PARQUET_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "aws"
    / "aws_cur_sample.parquet"
)

def main():

    print("Connecting to DuckDB...")

    con = duckdb.connect(str(DB_PATH))

    if not PARQUET_PATH.exists():
        print("AWS Parquet file not found!")
        con.close()
        return

    print("Loading AWS billing data...")

    con.execute("""
        CREATE OR REPLACE TABLE aws_billing AS
        SELECT *
        FROM read_parquet(?)
    """, [str(PARQUET_PATH)])

    count = con.execute(
        "SELECT COUNT(*) FROM aws_billing"
    ).fetchone()[0]

    print(f"AWS billing records loaded: {count}")

    print("\nTable details:")

    print(
        con.execute("DESCRIBE aws_billing").fetchdf()
    )

    print("\nFirst five records:")

    print(
        con.execute(
            "SELECT * FROM aws_billing LIMIT 5"
        ).fetchdf()
    )

    con.close()

    print("\nDuckDB setup completed successfully!")

if __name__ == "__main__":
    main()
