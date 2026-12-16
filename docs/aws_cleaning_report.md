# AWS cleaning report

- Rows read: 5000000
- Rows written: 5000000
- Rows dropped (empty or invalid date): 0
- Empty cost values set to 0 (both cost columns counted): 199798
- Negative cost values set to 0 (both cost columns counted): 50388
- Empty IDs, services or regions set to "unknown": 0

## Empty values per column

| Column | Before | After |
|---|---|---|
| bill/PayerAccountId | 0 | 0 |
| lineItem/UsageAccountId | 0 | 0 |
| lineItem/UsageStartDate | 0 | 0 |
| lineItem/UsageEndDate | 0 | 0 |
| lineItem/ProductCode | 0 | 0 |
| product/ProductName | 0 | 0 |
| product/regionCode | 0 | 0 |
| product/instanceType | 0 | 0 |
| lineItem/ResourceId | 0 | 0 |
| lineItem/LineItemType | 0 | 0 |
| lineItem/UsageAmount | 0 | 0 |
| lineItem/UnblendedCost | 99899 | 0 |
| lineItem/NetUnblendedCost | 99899 | 0 |
| pricing/publicOnDemandCost | 0 | 0 |
