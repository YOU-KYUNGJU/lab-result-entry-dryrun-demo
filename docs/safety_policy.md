# Safety Policy

## Disabled By Design

- commit/write operation: disabled
- submit/send operation: disabled
- no network target for production systems

## Data Rules

- use mock/sample identifiers only
- do not store cookies or session IDs
- do not include raw traces or request dumps
- do not include internal paths or operational data

## Validation Rules

- only `RESULT1` may change
- protected fields must remain unchanged
- if `expected_previous_value` does not match the mock current value, block the row

## Git Hygiene

- keep `runtime/` untracked
- do not commit generated reports unless intentionally sanitized examples
