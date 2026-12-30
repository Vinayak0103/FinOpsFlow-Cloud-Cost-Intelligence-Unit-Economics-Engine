# Azure Data Cleaning Report

## Overview

- Total Parquet files processed: 25,000
- Total records received: 5,000,000
- Records successfully cleaned: 5,000,000
- Records rejected during cleaning: 0

## Data Cleaning Operations

- Missing optional text fields replaced with `Unknown`: 0
- Invalid date entries found: 0
- Incorrect or invalid numeric values found: 0
- Negative cost values flagged for further review: 0

## Data Storage Locations

- Processed Azure data: `data/processed/azure/`
- Rejected Azure records: `data/rejected/azure/`

## Treatment of Negative Costs

Negative cost values were preserved in the cleaned dataset rather than removed.

These values require further examination, as they may indicate cloud billing credits, refunds, or other billing adjustments.