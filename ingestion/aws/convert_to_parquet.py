
import pandas as pd
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Input CSV file
CSV_PATH = PROJECT_ROOT / "data" / "raw" / "aws" / "aws_cur_sample.csv"

# Output Parquet file
PARQUET_PATH = PROJECT_ROOT / "data" / "raw" / "aws" / "aws_cur_sample.parquet"

def main():
    print("Reading AWS billing CSV...")

    df = pd.read_csv(CSV_PATH)

    print(f"Loaded {len(df)} rows")

    print("Converting CSV to Parquet...")

    df.to_parquet(PARQUET_PATH, index=False)

    print(f"Parquet file created: {PARQUET_PATH}")

    print("Conversion completed successfully!")

if __name__ == "__main__":
    main()
