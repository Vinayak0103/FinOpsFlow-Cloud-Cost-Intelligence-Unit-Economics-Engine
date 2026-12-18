
from pathlib import Path
import pandas as pd

# Input and output folders
INPUT_DIR = Path("data/processed/focus")
OUTPUT_DIR = Path("data/focus/azure")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Azure ServiceName to FOCUS ServiceCategory mapping
SERVICE_CATEGORY_MAPPING = {
    "Virtual Machines": "Compute",
    "Storage": "Storage",
    "SQL Database": "Database"
}


def map_service_categories():

    parquet_files = sorted(INPUT_DIR.glob("*.parquet"))

    if not parquet_files:
        raise FileNotFoundError(
            f"No Parquet files found in {INPUT_DIR}"
        )

    total_rows = 0
    unmapped_services = set()

    print(f"Found {len(parquet_files)} Parquet files.")

    for index, file_path in enumerate(parquet_files, start=1):

        df = pd.read_parquet(file_path)

        if "ServiceName" not in df.columns:
            raise ValueError(
                f"ServiceName column missing in {file_path.name}"
            )

        # Add ServiceCategory without changing ServiceName
        df["ServiceCategory"] = df["ServiceName"].map(
            SERVICE_CATEGORY_MAPPING
        )

        # Track services that do not have a mapping
        unknown = df.loc[
            df["ServiceCategory"].isna(), "ServiceName"
        ].dropna().unique()

        unmapped_services.update(unknown)

        # Save normalized Parquet file
        output_path = OUTPUT_DIR / file_path.name
        df.to_parquet(output_path, index=False)

        total_rows += len(df)

        if index % 1000 == 0:
            print(f"Processed {index}/{len(parquet_files)} files")

    print("\nServiceCategory mapping completed!")
    print(f"Files processed: {len(parquet_files)}")
    print(f"Total records: {total_rows}")
    print(f"Output directory: {OUTPUT_DIR}")

    if unmapped_services:
        print("Unmapped services:", sorted(unmapped_services))
    else:
        print("All services successfully mapped!")


if __name__ == "__main__":
    map_service_categories()
