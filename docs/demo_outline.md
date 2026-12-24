# Mid-review demo outline

Total time: about 15 minutes. Vinayak leads and keeps time.

| # | Part | Speaker | Time | What to show |
|---|---|---|---|---|
| 1 | Introduction | Vinayak | 2 min | The problem (two clouds, two bill formats), what FinOpsFlow does and the data flow |
| 2 | AWS data and cleaning | Vinayak | 2 min | `generate_cur.py`, then `docs/aws_cleaning_report.md` (empty values before and after) |
| 3 | Azure data and cleaning | Megha | 2 min | Azure generator and her cleaning report |
| 4 | Normalization audit | Megha | 3 min | The audit test passing: an AWS EC2 row and an Azure VM row have the same columns, types and ServiceCategory = Compute |
| 5 | ClickHouse speed test | Vinayak | 2 min | The `focus_billing` table (10M rows, partitioned by month) and `benchmark.py` finishing under 1 second |
| 6 | dbt summary tables and queries | Vinayak | 2 min | dbt output (cost per day, account and service category) and the sample queries |
| 7 | Documentation | Megha | 1 min | The glossary, column guides and `docs/` folder |
| 8 | Progress and next steps | Vinayak | 1 min | 10 commit days each, write-ups saved, then cost per user, dashboard and anomaly alerts |

## Before the demo
- Open Docker and run `docker compose up -d`.
- Check that `focus_billing` has 10,000,000 rows.
- Check that `git switch main` and `git pull` show the latest code, and that the tag `mid-review` exists.
- Run `python -m pytest tests` once and check it passes.

## If something fails
- ClickHouse is not running: open Docker, run `docker compose up -d`, wait 15 seconds.
- A live run is too slow: show the saved results in `docs/benchmark_results.md` and `docs/`.
