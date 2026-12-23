# Week 1 write-up: Vinayak Badola (AWS data + ClickHouse)

## Done this week
- Set up the GitHub repo with the folder structure, protected `main`, added teammates and created `intern-vinayak`.
- Wrote `docs/focus_schema.md` (shared FOCUS columns) and `docs/aws_columns.md` (AWS bill columns).
- Built `generate_cur.py`, which creates mock AWS bills (EC2, S3, RDS) and saves Parquet in chunks. Generated 5 million rows.
- Set up ClickHouse with Docker and loaded all 5 million raw rows with `load_parquet.py`.
- Wrote `clean_aws.py` to fix empty and negative costs. It cleaned 5 million rows and produced `docs/aws_cleaning_report.md`. Loaded a 100,000-row cleaned sample into ClickHouse.

## Challenges
Docker was not found by the terminal, so I installed it properly and fixed the path.

## Next week
AWS to FOCUS mapping, a ClickHouse FOCUS table, scaling to 10M+ rows, tests and the speed test.
