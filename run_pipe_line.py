
"""
FinOpsFlow - Main Pipeline Runner

This file coordinates the existing data processing
scripts so the project can be executed in one place.
"""

import subprocess
import sys


def run_stage(stage_name, script_path):
    """Execute one project script and report its result."""

    print(f"\nStarting: {stage_name}")

    try:
        subprocess.run(
            [sys.executable, script_path],
            check=True
        )

        print(f"Finished: {stage_name}")
        return True

    except subprocess.CalledProcessError:
        print(f"Error: {stage_name} did not complete.")
        return False


def main():
    print("=" * 50)
    print("FinOpsFlow - Pipeline Execution")
    print("=" * 50)

    stages = [
        # Add verified project scripts here in dependency order.
    ]

    for stage_name, script_path in stages:
        if not run_stage(stage_name, script_path):
            print("\nPipeline stopped because a stage failed.")
            sys.exit(1)

    print("\nFinOpsFlow pipeline completed successfully!")


if __name__ == "__main__":
    main()
