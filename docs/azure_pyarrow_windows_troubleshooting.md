# Azure FOCUS Pipeline – Windows PyArrow Troubleshooting 31/12/2026

## 1. Overview

During the Azure FOCUS pipeline testing process, an issue occurred while importing the PyArrow library on a Windows development environment.

The issue prevented the Azure FOCUS build script from completing its latest test.

## 2. Test Details

The following command was used:

```powershell
python scripts/build_azure_focus.py --rows 1000
```

The following error was returned:

```text
ImportError: DLL load failed while importing lib:
An Application Control policy has blocked this file.
```

## 3. Investigation Performed

The following checks were performed:

- Verified that PyArrow was installed in the Python virtual environment.
- Checked the installed PyArrow version (27.0.0).
- Executed `python -m pip check`, which reported no broken requirements.
- Tested the PyArrow import independently.
- Reviewed Windows Code Integrity event logs.
- Checked Avast and Windows Security protection history.

The independent PyArrow import produced the same DLL-blocking error.

Windows Code Integrity events 3077 and 3033 indicated that the `arrow.dll` file was blocked by an application control policy.

No matching Python or PyArrow detections were found in Avast or Windows Security Protection History.

## 4. Current Status

The latest Azure FOCUS test remains blocked at the PyArrow import stage.

This means the latest test has not confirmed whether the complete Azure transformation script executes successfully.

The issue has not been confirmed as a problem with the Azure transformation logic.

## 5. Recommended Next Steps

1. Run the same Azure FOCUS build test in another supported development environment.
2. Verify that the required PyArrow dependency imports successfully.
3. Check whether the Azure FOCUS Parquet output is generated.
4. Review the output and validate the resulting dataset.
5. Investigate the Windows application control policy through appropriate official support if the issue continues.

Security features should not be disabled or bypassed to resolve this issue.

## 6. Test Command for Revalidation

```powershell
python scripts/build_azure_focus.py --rows 1000
```

The test should be marked as successful only after the script completes and the expected output is validated.

## 7. Conclusion

The Azure FOCUS pipeline requires further validation because the latest local test was interrupted by a Windows application control restriction affecting PyArrow.

The investigation and test results are documented to support troubleshooting and continued development across team environments.