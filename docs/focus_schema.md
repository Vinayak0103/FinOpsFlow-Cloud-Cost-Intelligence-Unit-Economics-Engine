# FinOpsFlow shared FOCUS schema

Both the AWS and Azure mapping scripts must output exactly these columns.

| Column | Type | Example |
|---|---|---|
| ProviderName | string | AWS / Microsoft |
| BillingAccountId | string | 123456789012 |
| SubAccountId | string | AWS account or Azure subscription ID |
| ChargePeriodStart | timestamp | 2026-12-01 00:00 |
| ChargePeriodEnd | timestamp | 2026-12-01 01:00 |
| ServiceCategory | string | Compute / Storage / Databases / Networking |
| ServiceName | string | Amazon EC2 / Virtual Machines |
| RegionId | string | us-east-1 / eastus |
| ResourceId | string | i-0abc / /subscriptions/... |
| ChargeCategory | string | Usage / Purchase / Tax |
| ConsumedQuantity | decimal | 24.0 |
| BilledCost | decimal | 3.84 |
| EffectiveCost | decimal | 3.52 |
| ListCost | decimal | 4.10 |
