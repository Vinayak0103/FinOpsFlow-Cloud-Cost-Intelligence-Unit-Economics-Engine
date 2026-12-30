"""Run the whole FinOpsFlow pipeline with one command.

Run:  python run_pipeline.py               (rebuild everything, 10M AWS rows)
      python run_pipeline.py --skip-data   (keep the data files, reload and rebuild tables)
"""
import argparse
import subprocess
import sys
import time

PY = sys.executable
AWS = "data/focus/aws/aws_focus.parquet"
AZURE = "data/focus/azure/azure_focus.parquet"


def run(name, command, cwd=None):
    print(f"\n=== {name} ===", flush=True)
    start = time.time()
    subprocess.run(command, check=True, cwd=cwd)
    print(f"{name}: {time.time() - start:.0f} s", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--aws-rows", type=int, default=10_000_000)
    parser.add_argument("--azure-rows", type=int, default=200_000)
    parser.add_argument("--skip-data", action="store_true")
    args = parser.parse_args()

    if not args.skip_data:
        run("AWS data", [PY, "ingestion/aws/scale_to_10m.py", "--rows", str(args.aws_rows)])
        run("Azure data", [PY, "scripts/build_azure_focus.py", "--rows", str(args.azure_rows)])
        run("Users data", [PY, "analytics/generate_dau.py"])
    run("Load AWS", [PY, "olap/clickhouse/load_focus.py", "--file", AWS, "--reset"])
    run("Load Azure", [PY, "olap/clickhouse/load_focus.py", "--file", AZURE])
    run("Load users", [PY, "olap/clickhouse/load_dau.py"])
    run("dbt build", ["dbt", "build", "--profiles-dir", "."], cwd="dbt_finops/dbt_finops")
    run("Sample queries", [PY, "scripts/run_sample_queries.py"])
    print("\nPipeline finished")


if __name__ == "__main__":
    main()
