from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, UTC
from pathlib import Path
from typing import Any

from result_entry_dryrun import run_dryrun


def load_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return [{key: (value or "").strip() for key, value in row.items()} for row in reader]


def flatten_row(summary: dict[str, Any], row_index: int) -> dict[str, str]:
    target = summary["target"]
    planned = summary["planned_update"]
    result = summary["result"]
    protected_changed = [item["field"] for item in planned["protected_transport_diff"] if item["changed"]]
    return {
        "row_index": str(row_index),
        "ENTRY_NO": str(target["entry_no_masked"]),
        "ITEM_NM": str(target["item_name"]),
        "sample_no": str(target["sample_no"]),
        "expected_previous_value": str(target["expected_previous_value"]),
        "current_result1": str(planned["current_result1"]),
        "new_value": str(target["new_value"]),
        "status": str(result["status"]),
        "blocked_reason_group": str(result.get("blocked_reason_group", "")),
        "blocked_reasons": "; ".join(planned.get("commit_block_reasons", [])),
        "transport_changed_fields": "; ".join(planned.get("transport_changed_fields", [])),
        "protected_fields_changed": "; ".join(protected_changed),
    }


def run_batch(rows: list[dict[str, str]]) -> dict[str, Any]:
    row_summaries = [run_dryrun(row) for row in rows]
    report_rows = [flatten_row(summary, idx) for idx, summary in enumerate(row_summaries, start=1)]
    return {
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "project": "lab-result-entry-dryrun-demo",
        "mode": "batch-dry-run",
        "policy": {
            "commit_enabled": False,
            "write_operation_enabled": False,
            "submit_sent": False,
        },
        "input_row_count": len(rows),
        "processed_row_count": len(rows),
        "success_count": sum(1 for item in row_summaries if item["result"]["status"] == "dry_run"),
        "blocked_count": sum(1 for item in row_summaries if item["result"]["status"] == "blocked"),
        "warning_count": sum(1 for item in row_summaries if item.get("warnings")),
        "row_summaries": row_summaries,
        "report_rows": report_rows,
    }


def write_outputs(out_dir: Path, batch_summary: dict[str, Any]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "batch_summary.json").write_text(json.dumps(batch_summary, ensure_ascii=False, indent=2), encoding="utf-8")
    csv_path = out_dir / "batch_report.csv"
    md_path = out_dir / "batch_report.md"
    fieldnames = list(batch_summary["report_rows"][0].keys()) if batch_summary["report_rows"] else []
    if fieldnames:
        with csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(batch_summary["report_rows"])
    lines = [
        "# Batch Dry-Run Report",
        "",
        f"- input_row_count: `{batch_summary['input_row_count']}`",
        f"- processed_row_count: `{batch_summary['processed_row_count']}`",
        f"- success_count: `{batch_summary['success_count']}`",
        f"- blocked_count: `{batch_summary['blocked_count']}`",
        f"- warning_count: `{batch_summary['warning_count']}`",
        "",
        "## Blocked Reason Action Guide",
        "",
        "- `validation_error`: fix the CSV row",
        "- `item_not_supported`: remove or route the row elsewhere",
        "- `previous_value_mismatch`: check the expected previous value",
        "- `protected_field_changed`: unsafe, stop review",
        "- `non_result_field_changed`: unsafe, stop review",
        "",
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run sanitized lab-result batch dry-run demo.")
    parser.add_argument("--input-csv", required=True)
    parser.add_argument("--out-dir", default="runtime")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    rows = load_csv_rows(Path(args.input_csv))
    batch_summary = run_batch(rows)
    write_outputs(Path(args.out_dir), batch_summary)
    print(json.dumps(batch_summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

