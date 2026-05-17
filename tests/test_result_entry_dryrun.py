from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from batch_dryrun import run_batch
from result_entry_dryrun import run_dryrun


class ResultEntryDryRunTests(unittest.TestCase):
    def test_success_row_changes_only_result1(self) -> None:
        row = {
            "ENTRY_NO": "LAB-2026-0001",
            "ITEM_NM": "pH",
            "SAMPLE_NO": "#1",
            "RESULT_VALUE": "6.8",
            "EXPECTED_PREVIOUS_VALUE": "6.9",
            "MOCK_CURRENT_RESULT1": "6.9",
            "DTL_ITEM_IDX": "PH001",
            "RPT_SERIAL_NO": "1",
            "ENT_DTL_NO": "10",
            "REMARK": "ok",
        }
        summary = run_dryrun(row)
        self.assertEqual(summary["result"]["status"], "dry_run")
        self.assertEqual(summary["planned_update"]["transport_changed_fields"], ["RESULT1"])
        self.assertTrue(all(not item["changed"] for item in summary["planned_update"]["protected_transport_diff"]))
        self.assertFalse(summary["policy"]["write_operation_enabled"])
        self.assertFalse(summary["policy"]["submit_sent"])

    def test_previous_value_mismatch_blocks(self) -> None:
        row = {
            "ENTRY_NO": "LAB-2026-0002",
            "ITEM_NM": "pH",
            "SAMPLE_NO": "#1",
            "RESULT_VALUE": "6.7",
            "EXPECTED_PREVIOUS_VALUE": "5.5",
            "MOCK_CURRENT_RESULT1": "6.9",
            "DTL_ITEM_IDX": "PH001",
            "RPT_SERIAL_NO": "1",
            "ENT_DTL_NO": "11",
            "REMARK": "mismatch",
        }
        summary = run_dryrun(row)
        self.assertEqual(summary["result"]["status"], "blocked")
        self.assertEqual(summary["result"]["blocked_reason_group"], "previous_value_mismatch")

    def test_non_ph_item_blocks(self) -> None:
        row = {
            "ENTRY_NO": "LAB-2026-0003",
            "ITEM_NM": "EC",
            "SAMPLE_NO": "#1",
            "RESULT_VALUE": "1.2",
            "EXPECTED_PREVIOUS_VALUE": "1.0",
            "MOCK_CURRENT_RESULT1": "1.0",
            "DTL_ITEM_IDX": "EC001",
            "RPT_SERIAL_NO": "1",
            "ENT_DTL_NO": "12",
            "REMARK": "unsupported",
        }
        summary = run_dryrun(row)
        self.assertEqual(summary["result"]["status"], "blocked")
        self.assertEqual(summary["result"]["blocked_reason_group"], "item_not_supported")

    def test_batch_counts(self) -> None:
        rows = [
            {"ENTRY_NO": "LAB-2026-0001", "ITEM_NM": "pH", "SAMPLE_NO": "#1", "RESULT_VALUE": "6.8", "EXPECTED_PREVIOUS_VALUE": "6.9", "MOCK_CURRENT_RESULT1": "6.9", "DTL_ITEM_IDX": "PH001", "RPT_SERIAL_NO": "1", "ENT_DTL_NO": "10", "REMARK": "ok"},
            {"ENTRY_NO": "LAB-2026-0002", "ITEM_NM": "pH", "SAMPLE_NO": "#1", "RESULT_VALUE": "6.7", "EXPECTED_PREVIOUS_VALUE": "5.5", "MOCK_CURRENT_RESULT1": "6.9", "DTL_ITEM_IDX": "PH001", "RPT_SERIAL_NO": "1", "ENT_DTL_NO": "11", "REMARK": "mismatch"},
            {"ENTRY_NO": "LAB-2026-0003", "ITEM_NM": "EC", "SAMPLE_NO": "#1", "RESULT_VALUE": "1.2", "EXPECTED_PREVIOUS_VALUE": "1.0", "MOCK_CURRENT_RESULT1": "1.0", "DTL_ITEM_IDX": "EC001", "RPT_SERIAL_NO": "1", "ENT_DTL_NO": "12", "REMARK": "unsupported"},
        ]
        batch = run_batch(rows)
        self.assertEqual(batch["input_row_count"], 3)
        self.assertEqual(batch["success_count"], 1)
        self.assertEqual(batch["blocked_count"], 2)


if __name__ == "__main__":
    unittest.main()
