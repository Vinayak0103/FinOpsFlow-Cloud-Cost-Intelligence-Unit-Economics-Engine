# Azure Data Cleaning Report

## Summary

- Input Parquet files: 25000
- Total input rows: 5000000
- Cleaned rows: 5000000
- Rejected rows: 0

## Cleaning actions

- Missing optional text values filled with Unknown: 0
- Invalid dates detected: 0
- Invalid numeric values detected: 0
- Negative costs identified for investigation: 0

## Output directories

- Cleaned data: data/processed/azure/
- Rejected records: data/rejected/azure/

## Negative cost handling

Negative costs were retained in the cleaned dataset.
They should be investigated because they may represent
credits or billing adjustments.
