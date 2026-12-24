# FinOpsFlow: Cloud Cost Intelligence and Unit Economics Engine

FinOpsFlow converts AWS and Azure cloud bills into one standard format, stores them in a fast database and shows what cloud usage costs per day, per service and per user.

## About the project

### The problem
Companies pay AWS and Azure for cloud servers, storage and databases. The two clouds send bills in different formats, with millions of rows each, so it is hard to answer simple questions such as "how much did it cost to serve one premium user yesterday?" or "why did costs jump last week?".

### What FinOpsFlow does
1. **Creates realistic mock bills.** Python scripts generate AWS (CUR format) and Azure billing data, since we have no real bills. Some rows are messy on purpose (empty and negative costs).
2. **Cleans the data.** Empty costs become 0, empty dates are dropped, and empty IDs, services and regions become "unknown". Every fix is logged in a cleaning report.
3. **Converts both clouds to FOCUS.** FOCUS is the open standard for cloud billing columns. Every cloud's columns are renamed to the same 14 columns, for example AWS `lineItem/UnblendedCost` and Azure `CostInBillingCurrency` both become `BilledCost`.
4. **Stores the data in ClickHouse.** ClickHouse is a database built for adding up huge tables quickly. DuckDB is used for local testing.
5. **Builds summary tables with dbt.** SQL models give cost per day, per account and per service category.
6. **Unit economics (next phase).** Cost is joined with daily active users to get cost per user.
7. **Dashboard and alerts (next phase).** Apache Superset charts, plus a script that flags sudden cost spikes.

### What we prove at the mid review
- **Normalization audit:** an AWS EC2 row and an Azure VM row come out with identical columns, types and ServiceCategory.
- **Performance check:** summing `EffectiveCost` by month over 10 million rows must take under 1 second in ClickHouse. The results are saved in `docs/benchmark_results.md`.

### Tech stack
Python, pandas, PyArrow and Parquet, ClickHouse (Docker), DuckDB, dbt, pytest, Apache Superset (later).

### Team
| Person | Area |
|---|---|
| Vinayak Badola | AWS data, AWS to FOCUS mapping, ClickHouse, repository owner |
| Megha S Kumar | Azure data, Azure to FOCUS mapping, audit test |
| Navya Geetha Butti | DuckDB, dbt summary tables, data checks, dashboard |

### Project layout
| Folder | What is inside |
|---|---|
| `ingestion/aws/`, `ingestion/azure/` | Bill generators and cleaning scripts |
| `focus/` | AWS and Azure to FOCUS mapping, service categories, schema checker |
| `olap/clickhouse/`, `olap/duckdb/` | Database loaders and the benchmark |
| `dbt_finops/` | dbt models and tests |
| `tests/` | Automated tests |
| `docs/` | Schema, column guides, cleaning reports, benchmark results |

The data files are large and are never committed. They are created by the scripts.

## How to run

Needs Python 3, Git and Docker Desktop (give Docker about 5 GB of memory). The generated data takes about 2 GB of disk space.

### 1. Setup
```bash
git clone https://github.com/Vinayak0103/FinOpsFlow-Cloud-Cost-Intelligence-Unit-Economics-Engine.git
cd FinOpsFlow-Cloud-Cost-Intelligence-Unit-Economics-Engine
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
echo "CLICKHOUSE_PASSWORD=local_dev_only" > .env
docker compose up -d
```

### 2. AWS pipeline (generate, clean, convert to FOCUS), about 3 minutes
```bash
python ingestion/aws/scale_to_10m.py --rows 10000000
```
This writes `data/focus/aws/aws_focus.parquet` and the cleaning report `docs/aws_cleaning_report.md`.

### 3. Load into ClickHouse
```bash
python olap/clickhouse/load_focus.py --file data/focus/aws/aws_focus.parquet --reset
```

### 4. Speed test
```bash
python olap/clickhouse/benchmark.py
```
The result is saved in `docs/benchmark_results.md`.

### 5. Tests
```bash
python -m pytest tests
```
