"""Run the whole AWS pipeline at scale: generate -> clean -> map to FOCUS.

Example:
  python ingestion/aws/scale_to_10m.py --rows 10000000
Result: data/focus/aws/aws_focus.parquet
"""
import argparse
import subprocess
import sys
import time


def run(step, command):
    print(f"\n=== {step} ===", flush=True)
    start = time.time()
    subprocess.run(command, check=True)
    print(f"{step} took {time.time() - start:.0f} seconds", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=10_000_000)
    args = parser.parse_args()
    py = sys.executable

    run("1/3 Generate raw AWS bill", [py, "ingestion/aws/generate_cur.py", "--rows", str(args.rows)])
    run("2/3 Clean", [py, "ingestion/aws/clean_aws.py"])
    run("3/3 Map to FOCUS", [py, "focus/aws_mapping.py", "--out", "data/focus/aws/aws_focus.parquet"])
    print("\nDone. Next: python olap/clickhouse/load_focus.py --file data/focus/aws/aws_focus.parquet --reset")


if __name__ == "__main__":
    main()
