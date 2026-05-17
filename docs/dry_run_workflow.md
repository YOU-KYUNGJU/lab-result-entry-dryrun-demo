# Dry-Run Workflow

1. Load CSV input.
2. Normalize and validate each row.
3. Build a mock live state for the row.
4. Check whether `current_result1 == expected_previous_value`.
5. Prepare an update preview where only `RESULT1` changes.
6. Compute `protected_transport_diff`.
7. Mark the row as:
   - `dry_run`
   - `blocked`
8. Generate batch summary and operator-friendly reports.

## blocked_reason_group

- `validation_error`
- `item_not_supported`
- `previous_value_mismatch`
- `protected_field_changed`
- `non_result_field_changed`
- `unknown`
