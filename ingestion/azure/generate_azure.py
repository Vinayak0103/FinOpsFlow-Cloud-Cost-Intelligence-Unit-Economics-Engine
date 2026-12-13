
import csv
import random
import uuid
from datetime import date, timedelta
from pathlib import Path

#Configuration

random.seed(42)

NUMBER_OF_ROWS = 1000

OUTPUT_DIR = Path("data/raw/azure")
OUTPUT_FILE = OUTPUT_DIR / "azure_billing.csv"

#Azure Subscription

subscriptions = [
    {
        "SubscriptionId": str(uuid.uuid5(uuid.NAMESPACE_DNS, "finops-sub-001")),
        "SubscriptionName": "Production Subscription"
    },
    {
        "SubscriptionId": str(uuid.uuid5(uuid.NAMESPACE_DNS, "finops-sub-002")),
        "SubscriptionName": "Development Subscription"
    },
    {
        "SubscriptionId": str(uuid.uuid5(uuid.NAMESPACE_DNS, "finops-sub-003")),
        "SubscriptionName": "Testing Subscription"
    }
]

#Azure Regions

regions = [
    "centralindia",
    "eastus",
    "westus2",
    "westeurope",
    "southeastasia"
]

#Azure Services

services = {
    "Virtual Machines": {
        "MeterCategory": "Compute",
        "MeterNames": [
            "Standard_D2s_v3",
            "Standard_D4s_v3",
            "Standard_B2s"
        ],
        "UnitOfMeasure": "Hours",
        "RateRange": (0.05, 0.25)
    },

    "Storage": {
        "MeterCategory": "Storage",
        "MeterNames": [
            "Blob Storage",
            "File Storage",
            "Managed Disk"
        ],
        "UnitOfMeasure": "GB-Month",
        "RateRange": (0.01, 0.15)
    },

    "SQL Database": {
        "MeterCategory": "Databases",
        "MeterNames": [
            "General Purpose vCore",
            "Database Storage",
            "SQL Compute"
        ],
        "UnitOfMeasure": "Hours",
        "RateRange": (0.08, 0.40)
    }
}

#Resource group

resource_groups = [
    "rg-production",
    "rg-development",
    "rg-testing",
    "rg-finance",
    "rg-analytics"
]

#Generate Billing Records

records = []

start_date = date.today() - timedelta(days=30)

for i in range(NUMBER_OF_ROWS):

    subscription = random.choice(subscriptions)

    service_name = random.choice(list(services.keys()))
    service = services[service_name]

    region = random.choice(regions)

    resource_group = random.choice(resource_groups)

    quantity = round(random.uniform(1, 200), 2)

    rate = random.uniform(*service["RateRange"])

    cost = round(quantity * rate, 2)

    usage_date = start_date + timedelta(
        days=random.randint(0, 29)
    )

    resource_name = f"{service_name.replace(' ', '').lower()}-{i+1:04d}"

    resource_id = (
    f"/subscriptions/{subscription['SubscriptionId']}"
    f"/resourceGroups/{resource_group}"
    f"/providers/Microsoft.FinOps/{service_name.replace(' ', '')}"
    f"/{resource_name}"
)

    record = {
        "Date": usage_date.isoformat(),
        "SubscriptionId": subscription["SubscriptionId"],
        "SubscriptionName": subscription["SubscriptionName"],
        "ResourceGroup": resource_group,
        "ResourceName": resource_name,
        "ResourceId": resource_id,
        "ResourceLocation": region,
        "ServiceName": service_name,
        "MeterCategory": service["MeterCategory"],
        "MeterName": random.choice(service["MeterNames"]),
        "Quantity": quantity,
        "UnitOfMeasure": service["UnitOfMeasure"],
        "CostInBillingCurrency": cost,
        "BillingCurrency": "USD",
        "ChargeType": "Usage"
    }

    records.append(record)

#Save Dataset as CSV

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=records[0].keys()
    )

    writer.writeheader()
    writer.writerows(records)

# Display Results

print("Azure billing data generated successfully!")
print(f"Total records: {len(records)}")
print(f"Output file: {OUTPUT_FILE}")
print(f"Services: {list(services.keys())}")
print(f"Regions: {len(regions)}")
print(f"Subscriptions: {len(subscriptions)}")