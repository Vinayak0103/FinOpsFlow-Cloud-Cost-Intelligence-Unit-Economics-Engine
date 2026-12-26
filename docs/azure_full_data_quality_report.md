# Azure Full Dataset Data Quality Report

**Validation date:** 26 December 2026

## 1. Dataset Overview

- Cloud provider: Microsoft Azure
- Dataset location: `data/focus/azure/`
- Parquet files: 25,000
- Total records scanned: 5,000,000
- Total columns: 16

## 2. Validation Method

Used Python and DuckDB to scan all Parquet files.

Each column was checked for:
- NULL values
- Empty string values

## 3. Validation Results

| Column | NULL | Empty | Total Missing |
|---|---:|---:|---:|
| x_UsageDate | 0 | 0 | 0 |
| SubAccountId | 0 | 0 | 0 |
| SubAccountName | 0 | 0 | 0 |
| x_ResourceGroup | 0 | 0 | 0 |
| ResourceName | 0 | 0 | 0 |
| ResourceId | 0 | 0 | 0 |
| Region | 0 | 0 | 0 |
| ServiceName | 0 | 0 | 0 |
| x_MeterCategory | 0 | 0 | 0 |
| x_MeterName | 0 | 0 | 0 |
| x_Quantity | 0 | 0 | 0 |
| x_UnitOfMeasure | 0 | 0 | 0 |
| x_CostInBillingCurrency | 0 | 0 | 0 |
| BillingCurrency | 0 | 0 | 0 |
| ChargeCategory | 0 | 0 | 0 |
| ServiceCategory | 0 | 0 | 0 |

## 4. Final Summary

- Total records checked: 5,000,000
- Total columns checked: 16
- Total missing values: 0
- Validation status: PASSED

The complete Azure dataset passed the NULL and empty-string validation.
