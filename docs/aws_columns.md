# Main AWS bill (CUR) columns

| Column | Meaning |
|---|---|
| bill/PayerAccountId | Account that pays the bill |
| lineItem/UsageAccountId | Account that used the service |
| lineItem/UsageStartDate | Start of the usage period |
| lineItem/UsageEndDate | End of the usage period |
| lineItem/ProductCode | Short service code, such as AmazonEC2 |
| product/ProductName | Full service name |
| product/regionCode | Region, such as ap-south-1 |
| product/instanceType | Server or database size |
| lineItem/ResourceId | ID of the resource used |
| lineItem/LineItemType | Kind of charge, such as Usage or Tax |
| lineItem/UsageAmount | Quantity used |
| lineItem/UnblendedCost | Cost at the rate charged to that account |
| lineItem/NetUnblendedCost | Unblended cost after discounts |
| pricing/publicOnDemandCost | Cost at public list price |
