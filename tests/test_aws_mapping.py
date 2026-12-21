"""Tests for focus/aws_mapping.py (AWS -> FOCUS). Run:  pytest tests/test_aws_mapping.py"""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "focus"))
import aws_mapping  # noqa: E402
from service_categories import ALLOWED_CATEGORIES, SERVICE_MAP  # noqa: E402

EXPECTED_COLUMNS = [
    "ProviderName", "BillingAccountId", "SubAccountId", "ChargePeriodStart",
    "ChargePeriodEnd", "ServiceCategory", "ServiceName", "RegionId", "ResourceId",
    "ChargeCategory", "ConsumedQuantity", "BilledCost", "EffectiveCost", "ListCost",
]


def raw_row(code="AmazonEC2", product="Amazon Elastic Compute Cloud", line_type="Usage"):
    return {
        "bill/PayerAccountId": "111111111111",
        "lineItem/UsageAccountId": "222222222222",
        "lineItem/UsageStartDate": pd.Timestamp("2026-11-01 00:00:00"),
        "lineItem/UsageEndDate": pd.Timestamp("2026-11-01 01:00:00"),
        "lineItem/ProductCode": code,
        "product/ProductName": product,
        "product/regionCode": "us-east-1",
        "product/instanceType": "t3.micro",
        "lineItem/ResourceId": "i-0abc",
        "lineItem/LineItemType": line_type,
        "lineItem/UsageAmount": 0.5,
        "lineItem/UnblendedCost": 3.84,
        "lineItem/NetUnblendedCost": 3.52,
        "pricing/publicOnDemandCost": 4.10,
    }


def convert(*rows):
    return aws_mapping.to_focus(pd.DataFrame(list(rows)))


def test_output_has_exactly_the_shared_columns_in_order():
    assert list(convert(raw_row()).columns) == EXPECTED_COLUMNS


@pytest.mark.parametrize("code,name,category", [
    ("AmazonEC2", "Amazon EC2", "Compute"),
    ("AmazonS3", "Amazon S3", "Storage"),
    ("AmazonRDS", "Amazon RDS", "Databases"),
])
def test_service_name_and_category(code, name, category):
    row = convert(raw_row(code=code)).iloc[0]
    assert row["ServiceName"] == name
    assert row["ServiceCategory"] == category


def test_unknown_service_is_other_and_keeps_product_name():
    row = convert(raw_row(code="AmazonSomethingNew", product="Amazon Something New")).iloc[0]
    assert row["ServiceCategory"] == "Other"
    assert row["ServiceName"] == "Amazon Something New"


def test_costs_and_quantity_are_mapped():
    row = convert(raw_row()).iloc[0]
    assert row["BilledCost"] == 3.84
    assert row["EffectiveCost"] == 3.52
    assert row["ListCost"] == 4.10
    assert row["ConsumedQuantity"] == 0.5


def test_ids_region_and_provider():
    row = convert(raw_row()).iloc[0]
    assert row["ProviderName"] == "AWS"
    assert row["BillingAccountId"] == "111111111111"
    assert row["SubAccountId"] == "222222222222"
    assert row["RegionId"] == "us-east-1"
    assert row["ResourceId"] == "i-0abc"


@pytest.mark.parametrize("line_type,expected", [
    ("Usage", "Usage"), ("Tax", "Tax"), ("Credit", "Credit"), ("Fee", "Purchase"),
])
def test_charge_category(line_type, expected):
    assert convert(raw_row(line_type=line_type)).iloc[0]["ChargeCategory"] == expected


def test_cost_columns_are_float_and_dates_are_timestamps():
    out = convert(raw_row())
    for col in ["ConsumedQuantity", "BilledCost", "EffectiveCost", "ListCost"]:
        assert str(out[col].dtype) == "float64"
    assert pd.api.types.is_datetime64_any_dtype(out["ChargePeriodStart"])
    assert pd.api.types.is_datetime64_any_dtype(out["ChargePeriodEnd"])


def test_every_mapped_category_is_allowed():
    for _, category in SERVICE_MAP.values():
        assert category in ALLOWED_CATEGORIES
