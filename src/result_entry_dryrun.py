from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from typing import Any

from masking import mask_identifier

DEFAULT_ITEM_NAME = "pH"
DEFAULT_RESULT_FIELD = "RESULT1"
PROTECTED_FIELDS = ["BARO_VALUE", "DTL_ITEM_NM", "REMARK_KO", "REMARK_EN", "REMARK_JP"]


@dataclass
class DryRunPolicy:
    commit_enabled: bool = False
    write_operation_enabled: bool = False
    submit_sent: bool = False
    transport_mode: str = "mock_template_preserved"


def build_mock_live_state(row: dict[str, str]) -> dict[str, str]:
    current = row.get("MOCK_CURRENT_RESULT1") or row.get("EXPECTED_PREVIOUS_VALUE") or ""
    return {
        "RESULT1": current,
        "BARO_VALUE": row.get("MOCK_BARO_VALUE", "4.0 ~ 7.5"),
        "DTL_ITEM_NM": row.get("MOCK_DTL_ITEM_NM", "pH measurement"),
        "REMARK_KO": row.get("MOCK_REMARK_KO", "buffered sample"),
        "REMARK_EN": row.get("MOCK_REMARK_EN", "buffered sample"),
        "REMARK_JP": row.get("MOCK_REMARK_JP", "buffered sample"),
        "DTL_ITEM_IDX": row.get("DTL_ITEM_IDX", "PH001"),
        "RPT_SERIAL_NO": row.get("RPT_SERIAL_NO", "1"),
        "ENT_DTL_NO": row.get("ENT_DTL_NO", "1"),
        "SAMPLE_NO": row.get("SAMPLE_NO", "#1"),
    }


def validate_row(row: dict[str, str]) -> list[str]:
    errors: list[str] = []
    for key in ["ENTRY_NO", "ITEM_NM", "RESULT_VALUE", "EXPECTED_PREVIOUS_VALUE", "DTL_ITEM_IDX", "RPT_SERIAL_NO", "ENT_DTL_NO"]:
        if not (row.get(key) or "").strip():
            errors.append(f"{key}_missing")
    if (row.get("ITEM_NM") or "") != DEFAULT_ITEM_NAME:
        errors.append("ITEM_NM_must_be_pH")
    return errors


def build_protected_transport_diff(before: dict[str, str], after: dict[str, str]) -> list[dict[str, Any]]:
    return [
        {"field": field, "before": before.get(field, ""), "after": after.get(field, ""), "changed": before.get(field, "") != after.get(field, "")}
        for field in PROTECTED_FIELDS
    ]


def classify_blocked_reason_group(reasons: list[str]) -> str:
    joined = " ".join(reasons)
    if "ITEM_NM_must_be_pH" in joined:
        return "item_not_supported"
    if "missing" in joined:
        return "validation_error"
    if "expected_previous_value_mismatch" in joined:
        return "previous_value_mismatch"
    if "protected_field_changed" in joined:
        return "protected_field_changed"
    if "non_result_field_changed" in joined:
        return "non_result_field_changed"
    return "unknown"


def run_dryrun(row: dict[str, str]) -> dict[str, Any]:
    policy = DryRunPolicy()
    errors = validate_row(row)
    live = build_mock_live_state(row)
    target_after = deepcopy(live)
    target_after[DEFAULT_RESULT_FIELD] = row.get("RESULT_VALUE", "")

    transport_changed_fields = [key for key in target_after if live.get(key) != target_after.get(key)]
    protected_diff = build_protected_transport_diff(live, target_after)
    warnings: list[str] = []
    block_reasons: list[str] = []

    if errors:
        block_reasons.extend(errors)
    if live.get(DEFAULT_RESULT_FIELD, "") != row.get("EXPECTED_PREVIOUS_VALUE", ""):
        block_reasons.append("expected_previous_value_mismatch")
    if any(item["changed"] for item in protected_diff):
        block_reasons.append("protected_field_changed")
    if any(field != DEFAULT_RESULT_FIELD for field in transport_changed_fields):
        block_reasons.append("non_result_field_changed")

    status = "blocked" if block_reasons else "dry_run"
    return {
        "project": "lab-result-entry-dryrun-demo",
        "mode": "dry-run",
        "target": {
            "entry_no_display": row.get("ENTRY_NO", ""),
            "entry_no_masked": mask_identifier(row.get("ENTRY_NO", "")),
            "item_name": row.get("ITEM_NM", ""),
            "sample_no": row.get("SAMPLE_NO", ""),
            "ent_dtl_no": row.get("ENT_DTL_NO", ""),
            "rpt_serial_no": row.get("RPT_SERIAL_NO", ""),
            "dtl_item_idx": row.get("DTL_ITEM_IDX", ""),
            "expected_previous_value": row.get("EXPECTED_PREVIOUS_VALUE", ""),
            "new_value": row.get("RESULT_VALUE", ""),
            "result_field_name": DEFAULT_RESULT_FIELD,
        },
        "policy": policy.__dict__,
        "current_server_state": {
            "RESULT1": {"decoded": live["RESULT1"], "raw_transport": live["RESULT1"]}
        },
        "planned_update": {
            "current_result1": live["RESULT1"],
            "planned_result1": target_after["RESULT1"],
            "transport_changed_fields": transport_changed_fields,
            "protected_transport_diff": protected_diff,
            "before_after": {"before": live["RESULT1"], "after": target_after["RESULT1"]},
            "commit_block_reasons": block_reasons,
        },
        "warnings": warnings,
        "result": {
            "status": status,
            "blocked_reason_group": classify_blocked_reason_group(block_reasons) if block_reasons else "",
            "message": "No write or submit action was performed." if status == "dry_run" else "; ".join(block_reasons),
        },
    }
