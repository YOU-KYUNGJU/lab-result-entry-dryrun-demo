# Laboratory Result-Entry Dry-Run Automation Demo

A sanitized portfolio project that demonstrates a safe **laboratory result-entry dry-run workflow** before any write or submission step.

This repository is intentionally designed as a **read-only validation demo**.

- no production server connection
- no real company or internal system data
- no real session or cookie data
- no write or submit operation

## Overview

This demo shows how a result-entry workflow can be reviewed safely before any data submission is considered.

The example logic focuses on a single allowed result field change while protecting every other critical field.

- allowed changed field: `RESULT1`
- protected fields:
  - `BARO_VALUE`
  - `DTL_ITEM_NM`
  - `REMARK_KO`
  - `REMARK_EN`
  - `REMARK_JP`
- write operation: disabled by design
- submit/send operation: disabled by design

## Features

- Safe dry-run workflow before data submission
- `RESULT1`-only diff validation
- Protected field checks
- CSV batch dry-run validation
- Markdown / JSON report output
- Masked identifiers in summaries and reports
- Write operation disabled by design
- No production server or real data included

## Project Structure

```text
lab-result-entry-dryrun-demo/
  README.md
  .gitignore
  docs/
    design.md
    safety_policy.md
    dry_run_workflow.md
  examples/
    result_entries.example.csv
    dryrun_summary.example.json
  src/
    masking.py
    result_entry_dryrun.py
    batch_dryrun.py
  tests/
    test_result_entry_dryrun.py
```

## Example Files

- CSV input example: `examples/result_entries.example.csv`
- Dry-run summary example: `examples/dryrun_summary.example.json`

## Usage

Run the batch dry-run demo with the included example CSV:

```powershell
python .\src\batch_dryrun.py --input-csv .\examples\result_entries.example.csv --out-dir .\runtime
```

Expected outputs:

- `runtime/batch_summary.json`
- `runtime/batch_report.csv`
- `runtime/batch_report.md`

## Test

Run the test suite:

```powershell
python -m unittest .\tests\test_result_entry_dryrun.py
```

Optional compile check:

```powershell
python -m py_compile .\src\masking.py .\src\result_entry_dryrun.py .\src\batch_dryrun.py .\tests\test_result_entry_dryrun.py
```

## Security / Privacy

This demo is sanitized for public sharing.

It does **not** include:

- any real company name
- any production server address
- any real action name from an internal system
- any real receipt or submission number
- any `JSESSIONID`, cookie, or credential value
- any raw request / response dump
- any trace export from debugging tools
- any internal filesystem path from the original workspace
- any operational or customer data

## Safety Model

The demo intentionally blocks any path that would look like a write workflow.

- `commit_enabled = false`
- `write_operation_enabled = false`
- `submit_sent = false`
- protected fields must remain unchanged
- rows are blocked if the expected previous value does not match the mock current value

## Public Portfolio Readiness

This folder is intended to be safe for a public GitHub portfolio repository after final review.

Before publishing:

- confirm all example data remains mock-only
- confirm `runtime/` stays untracked
- confirm generated outputs are not committed
- confirm no write/submit feature is introduced later
