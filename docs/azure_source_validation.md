# Azure Source Data Validation Report

## 1. Dataset Overview
- Cloud Provider: Microsoft Azure
- Total Records: 5,000,000
- Total Parquet Files: 25,000
- Source Columns: 16

## 2. Data Quality Checks
- All 16 source columns inspected.
- NULL values: 0.
- Empty string values: 0 (verified separately using DuckDB).
- Data types inspected successfully.
- ServiceCategory values identified: Compute, Database, Storage.

## 3. Date Coverage
- First Usage Date: 2026-11-15
- Last Usage Date: 2026-12-14
- Unique Usage Dates: 30
- Missing Calendar Dates: 0

## 4. Pending Standardization
- Map Database to Databases.
- Confirm BillingAccountId convention.
- Confirm ChargePeriodStart and ChargePeriodEnd convention.

## 5. Conclusion
The Azure source dataset contains 5 million records across 25,000 Parquet files. All 16 source columns have passed NULL validation, and the separate DuckDB check found no empty string values. All 30 calendar dates in the reporting period are represented.

Source-level validation is complete. Final shared-schema standardization remains pending confirmation of the field conventions listed above.
