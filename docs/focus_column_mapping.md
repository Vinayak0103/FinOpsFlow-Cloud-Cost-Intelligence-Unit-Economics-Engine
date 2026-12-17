# Azure to FOCUS Column Mapping Documentation

<!-- This document explains how the Azure billing dataset is being prepared for FOCUS standardization. -->

## 1. Overview

As part of Week 2 of the Azure Data Pipeline project, the existing Azure billing dataset is being standardized using FOCUS-aligned column names.

The main goal is to organize the billing data in a consistent format so that it can be used for further processing, analysis, and audit validation.

- **Source dataset:** `data/processed/azure/`
- **Standardized dataset:** `data/processed/focus/`
- **File format:** Parquet
- **Reference specification:** FOCUS 1.5

## 2. Azure to FOCUS Column Mapping

<!-- The following mapping shows how each Azure source column is represented in the standardized dataset. -->

The existing dataset contains 15 columns. Each column has been reviewed, and a corresponding standardized name has been assigned where appropriate.

| No. | Azure Source Column | Standardized Column | Description |
|---|---|---|---|
| 1 | Date | x_UsageDate | Stores the original date associated with resource usage. |
| 2 | SubscriptionId | SubAccountId | Identifies the Azure subscription. |
| 3 | SubscriptionName | SubAccountName | Stores the subscription name. |
| 4 | ResourceGroup | x_ResourceGroup | Identifies the Azure resource group. |
| 5 | ResourceName | ResourceName | Stores the name of the cloud resource. |
| 6 | ResourceId | ResourceId | Contains the unique resource identifier. |
| 7 | ResourceLocation | Region | Identifies the Azure resource region. |
| 8 | ServiceName | ServiceName | Specifies the Azure service associated with the resource. |
| 9 | MeterCategory | x_MeterCategory | Stores the original Azure meter category. |
| 10 | MeterName | x_MeterName | Identifies the billing meter. |
| 11 | Quantity | x_Quantity | Stores the recorded usage quantity. |
| 12 | UnitOfMeasure | x_UnitOfMeasure | Specifies the unit used to measure consumption. |
| 13 | CostInBillingCurrency | x_CostInBillingCurrency | Stores the generated cost value. |
| 14 | BillingCurrency | BillingCurrency | Identifies the billing currency. |
| 15 | ChargeType | ChargeCategory | Identifies the type of charge recorded. |

## 3. Standard FOCUS Columns and Custom Extensions

During the mapping process, standard FOCUS column names are used where the source data has a compatible meaning.

For fields that do not yet have a verified equivalent in the FOCUS specification, the original information is retained using an `x_` prefix.

This helps preserve Azure-specific billing details without assigning incorrect standard column names.

## 4. Standardization Process

<!-- These are the main steps followed by the Python standardization script. -->

The standardization process is carried out using Python and Pandas.

The following steps are performed:

1. Read the cleaned Azure Parquet files from the processed data directory.
2. Check whether all expected Azure columns are available.
3. Rename the columns according to the defined mapping.
4. Retain the original data values during the transformation.
5. Save the standardized records in Parquet format.
6. Store the output in a separate FOCUS directory.

## 5. Data Preservation

The transformation focuses on renaming columns while keeping the original data values unchanged.

The cleaned Azure dataset is preserved in its original location. The standardized dataset is stored separately so that both versions remain available for comparison and validation.

## 6. Output Details

<!-- This section records where the source and standardized datasets are stored. -->

| Item | Details |
|---|---|
| Source directory | `data/processed/azure/` |
| Output directory | `data/processed/focus/` |
| Input format | Parquet |
| Output format | Parquet |
| Number of source columns | 15 |
| Number of output columns | 15 |

## 7. Scope and Limitations

The current implementation covers the initial Azure-to-FOCUS column mapping.

It should be treated as a preliminary standardization step rather than a fully FOCUS-compliant dataset. Further work is needed to check mandatory fields, data definitions, data types, valid values, and other specification requirements.

The generated cost value is retained as an Azure-specific extension until its compatibility with the standard FOCUS cost definitions is established.

## 8. Next Steps

The following activities are planned for the next stages of the project:

- Map Azure service information to the appropriate FOCUS `ServiceCategory`.
- Complete the normalized dataset.
- Develop schema and normalization audit tests.
- Run validation checks and document the results.
- Compare the final dataset against the selected FOCUS specification.

**Current Status:** Preliminary Azure-to-FOCUS column mapping documented.