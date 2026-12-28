"""Audit: an AWS EC2 row and an Azure VM row must have the same FOCUS format.

Run:  python -m pytest tests/test_normalization_audit.py -v -rs
"""
from pathlib import Path

import pyarrow.compute as pc
import pyarrow.parquet as pq
import pytest

COLUMNS = [
    "ProviderName", "BillingAccountId", "SubAccountId", "ChargePeriodStart",
    "ChargePeriodEnd", "ServiceCategory", "ServiceName", "RegionId", "ResourceId",
    "ChargeCategory", "ConsumedQuantity", "BilledCost", "EffectiveCost", "ListCost",
]
AWS_FILE = Path("data/focus/aws/aws_focus_sample.parquet")
AZURE_FILES = sorted(Path("data/focus/azure").glob("*.parquet"))

pytestmark = pytest.mark.skipif(
    not (AWS_FILE.exists() and AZURE_FILES), reason="AWS or Azure FOCUS file is missing")


def first_row(path, service):
    table = pq.read_table(path)
    rows = table.filter(pc.equal(table["ServiceName"], service))
    assert rows.num_rows > 0, f"no {service} row in {path}"
    return rows.slice(0, 1).to_pylist()[0]


def test_both_files_have_the_shared_columns():
    assert pq.read_schema(AWS_FILE).names == COLUMNS
    assert pq.read_schema(AZURE_FILES[0]).names == COLUMNS


def test_both_files_have_the_same_types():
    assert pq.read_schema(AWS_FILE).types == pq.read_schema(AZURE_FILES[0]).types


def test_ec2_row_matches_vm_row():
    ec2 = first_row(AWS_FILE, "Amazon EC2")
    vm = first_row(AZURE_FILES[0], "Virtual Machines")
    assert list(ec2) == list(vm) == COLUMNS
    assert ec2["ProviderName"] == "AWS"
    assert vm["ProviderName"] == "Microsoft"
    assert ec2["ServiceCategory"] == vm["ServiceCategory"] == "Compute"
    assert None not in ec2.values() and None not in vm.values()
