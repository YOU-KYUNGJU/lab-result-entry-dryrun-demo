# Design

## Goal

Provide a public-safe demonstration of a result-entry dry-run workflow.

## Constraints

- no production connectivity
- no real server address
- no real action name
- no real receipt number
- no real credentials
- no write operation

## Core Design

1. Read a CSV row.
2. Build a mock live state.
3. Validate row requirements.
4. Compare current result with expected previous value.
5. Produce a diff that allows only `RESULT1` to change.
6. Verify protected fields remain unchanged.
7. Emit masked row summaries and batch reports.

## Protected Fields

- `BARO_VALUE`
- `DTL_ITEM_NM`
- `REMARK_KO`
- `REMARK_EN`
- `REMARK_JP`

## Output Model

- per-row summary JSON
- batch summary JSON
- batch CSV report
- batch Markdown report
