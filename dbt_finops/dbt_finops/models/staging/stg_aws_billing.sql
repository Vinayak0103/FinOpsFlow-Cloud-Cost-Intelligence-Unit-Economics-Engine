
{{ config(materialized='view') }}

SELECT
    "bill/PayerAccountId" AS payer_account_id,
    "lineItem/UsageAccountId" AS usage_account_id,

    TRY_CAST("lineItem/UsageStartDate" AS TIMESTAMPTZ)
        AS usage_start_date,

    TRY_CAST("lineItem/UsageEndDate" AS TIMESTAMPTZ)
        AS usage_end_date,

    "lineItem/ProductCode" AS product_code,
    "product/ProductName" AS product_name,
    "product/regionCode" AS region,
    "product/instanceType" AS instance_type,
    "lineItem/ResourceId" AS resource_id,
    "lineItem/LineItemType" AS line_item_type,

    "lineItem/UsageAmount" AS usage_amount,
    "lineItem/UnblendedCost" AS unblended_cost,
    "lineItem/NetUnblendedCost" AS net_unblended_cost,
    "pricing/publicOnDemandCost" AS public_on_demand_cost

FROM {{ source('aws_raw', 'aws_billing') }}

