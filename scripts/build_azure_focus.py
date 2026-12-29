"""Build data/focus/azure/azure_focus.parquet using Megha's Azure scripts.

Run:  python scripts/build_azure_focus.py --rows 200000
Works in a temporary folder, so other Azure files are not touched.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "focus"))
from azure_mapping import FOCUS_SCHEMA, transform_file  # noqa: E402

STEPS = ["generate_azure.py", "clean_azure.py", "standardize_focus.py", "map_service_category.py"]
OUT = ROOT / "data/focus/azure/azure_focus.parquet"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=200_000)
    args = parser.parse_args()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT / "data") as tmp:
        tmp = Path(tmp)
        for name in STEPS:
            code = (ROOT / "ingestion/azure" / name).read_text(encoding="utf-8")
            if name == "generate_azure.py":
                assert "NUMBER_OF_ROWS = 5_000_000" in code, "row setting not found"
                code = code.replace("NUMBER_OF_ROWS = 5_000_000", f"NUMBER_OF_ROWS = {args.rows}")
            (tmp / name).write_text(code, encoding="utf-8")
            print(f"Running {name} ...", flush=True)
            subprocess.run([sys.executable, name], cwd=tmp, check=True, stdout=subprocess.DEVNULL)

        rows = 0
        with pq.ParquetWriter(OUT, FOCUS_SCHEMA) as writer:
            for source in sorted((tmp / "data/focus/azure").glob("*.parquet")):
                part = tmp / "part.parquet"
                rows += transform_file(source, part)
                writer.write_table(pq.read_table(part, schema=FOCUS_SCHEMA))
    print(f"Saved {OUT.relative_to(ROOT)} with {rows:,} rows")


if __name__ == "__main__":
    main()
