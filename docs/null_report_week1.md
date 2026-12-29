# Null report (AWS before and after cleaning, Azure final)

```

========================================
       FINOPSFLOW DATA QUALITY CHECK
========================================
File Name     : aws_cur.parquet
Total Rows    : 10000000
Total Columns : 14

COLUMN-WISE MISSING VALUE REPORT
----------------------------------------
bill/PayerAccountId: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/UsageAccountId: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/UsageStartDate: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/UsageEndDate: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/ProductCode: NULL=0, EMPTY=0, TOTAL MISSING=0
product/ProductName: NULL=0, EMPTY=0, TOTAL MISSING=0
product/regionCode: NULL=0, EMPTY=0, TOTAL MISSING=0
product/instanceType: NULL=0, EMPTY=2500323, TOTAL MISSING=2500323
lineItem/ResourceId: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/LineItemType: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/UsageAmount: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/UnblendedCost: NULL=200062, EMPTY=0, TOTAL MISSING=200062
lineItem/NetUnblendedCost: NULL=200062, EMPTY=0, TOTAL MISSING=200062
pricing/publicOnDemandCost: NULL=0, EMPTY=0, TOTAL MISSING=0

----------------------------------------
Total Missing Values: 2900447
========================================
Data quality analysis completed successfully.

========================================
       FINOPSFLOW DATA QUALITY CHECK
========================================
File Name     : aws_cur_clean.parquet
Total Rows    : 10000000
Total Columns : 14

COLUMN-WISE MISSING VALUE REPORT
----------------------------------------
bill/PayerAccountId: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/UsageAccountId: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/UsageStartDate: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/UsageEndDate: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/ProductCode: NULL=0, EMPTY=0, TOTAL MISSING=0
product/ProductName: NULL=0, EMPTY=0, TOTAL MISSING=0
product/regionCode: NULL=0, EMPTY=0, TOTAL MISSING=0
product/instanceType: NULL=0, EMPTY=2500323, TOTAL MISSING=2500323
lineItem/ResourceId: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/LineItemType: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/UsageAmount: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/UnblendedCost: NULL=0, EMPTY=0, TOTAL MISSING=0
lineItem/NetUnblendedCost: NULL=0, EMPTY=0, TOTAL MISSING=0
pricing/publicOnDemandCost: NULL=0, EMPTY=0, TOTAL MISSING=0

----------------------------------------
Total Missing Values: 2500323
========================================
Data quality analysis completed successfully.

========================================
       FINOPSFLOW DATA QUALITY CHECK
========================================
File Name     : azure_focus.parquet
Total Rows    : 200000
Total Columns : 14

COLUMN-WISE MISSING VALUE REPORT
----------------------------------------
ProviderName: NULL=0, EMPTY=0, TOTAL MISSING=0
BillingAccountId: NULL=0, EMPTY=0, TOTAL MISSING=0
SubAccountId: NULL=0, EMPTY=0, TOTAL MISSING=0
ChargePeriodStart: NULL=0, EMPTY=0, TOTAL MISSING=0
ChargePeriodEnd: NULL=0, EMPTY=0, TOTAL MISSING=0
ServiceCategory: NULL=0, EMPTY=0, TOTAL MISSING=0
ServiceName: NULL=0, EMPTY=0, TOTAL MISSING=0
RegionId: NULL=0, EMPTY=0, TOTAL MISSING=0
ResourceId: NULL=0, EMPTY=0, TOTAL MISSING=0
ChargeCategory: NULL=0, EMPTY=0, TOTAL MISSING=0
ConsumedQuantity: NULL=0, EMPTY=0, TOTAL MISSING=0
BilledCost: NULL=0, EMPTY=0, TOTAL MISSING=0
EffectiveCost: NULL=0, EMPTY=0, TOTAL MISSING=0
ListCost: NULL=0, EMPTY=0, TOTAL MISSING=0

----------------------------------------
Total Missing Values: 0
========================================
Data quality analysis completed successfully.
```
