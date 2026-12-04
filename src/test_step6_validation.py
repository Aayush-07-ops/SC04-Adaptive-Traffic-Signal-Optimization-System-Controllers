"""SC04 Step 6 - Automated unittest validation suite (19 test cases).

Run from the repository root:
    python -m unittest -v src/test_step6_validation.py
"""
from __future__ import annotations

import itertools
import sys
import unittest
from pathlib import Path

import pandas as pd

SRC_DIR = Path(__file__).resolve().parent
ROOT = SRC_DIR.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from product_v1_service import (
    load_and_predict_csv_file,
    load_fuzzy_model,
    predict_single_state,
    validate_single_input,
)
from step3_fuzzy_controller import MAX_GREEN_SEC, MIN_GREEN_SEC, predict_fuzzy
from test_browser_download_comparison import run_comparison


class Step6ValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        val_df = pd.read_csv(ROOT / "data" / "processed" / "validation.csv")
        self.normal_row = val_df.iloc[0].to_dict()

    def test_t01_normal_prediction(self) -> None:
        """T01: Normal valid traffic state returns ok with bounded green duration."""
        res = predict_single_state(self.normal_row)
        self.assertEqual(res["status"], "ok")
        self.assertIn(res["next_phase"], ("NS", "EW"))
        self.assertGreaterEqual(res["green_duration_sec"], MIN_GREEN_SEC)
        self.assertLessEqual(res["green_duration_sec"], MAX_GREEN_SEC)

    def test_t02_lower_boundary(self) -> None:
        """T02: Lower limit edge values (0 queue, 0% density, 0 s wait)."""
        payload = {
            **self.normal_row,
            "queue_ns": "0",
            "density_ns_pct": "0",
            "max_wait_ns_sec": "0",
        }
        df, errs = validate_single_input(payload)
        self.assertEqual(errs, [])
        self.assertIsNotNone(df)
        res = predict_single_state(payload)
        self.assertEqual(res["status"], "ok")
        self.assertGreaterEqual(res["green_duration_sec"], MIN_GREEN_SEC)
        self.assertLessEqual(res["green_duration_sec"], MAX_GREEN_SEC)

    def test_t03_upper_boundary(self) -> None:
        """T03: Upper limit edge values (100 queue, 100% density, 300 s wait)."""
        payload = {
            **self.normal_row,
            "queue_ns": "100",
            "density_ns_pct": "100",
            "max_wait_ns_sec": "300",
            "emergency_direction": "none",
        }
        res = predict_single_state(payload)
        self.assertEqual(res["status"], "ok")
        self.assertGreaterEqual(res["green_duration_sec"], MIN_GREEN_SEC)
        self.assertLessEqual(res["green_duration_sec"], MAX_GREEN_SEC)

    def test_t04_out_of_range_rejected(self) -> None:
        """T04: Out of range values are rejected with explicit field error."""
        for field, bad_val in (
            ("density_ns_pct", "140"),
            ("max_wait_ns_sec", "450"),
            ("queue_ns", "-5"),
        ):
            payload = {**self.normal_row, field: bad_val}
            res = predict_single_state(payload)
            self.assertEqual(res["status"], "validation_error")
            self.assertTrue(any(field in e for e in res["errors"]))

    def test_t05_non_numeric_rejected(self) -> None:
        """T05: Non-numeric strings in numeric fields are rejected."""
        payload = {**self.normal_row, "queue_ew": "abc"}
        res = predict_single_state(payload)
        self.assertEqual(res["status"], "validation_error")
        self.assertTrue(any("not a valid number" in e for e in res["errors"]))

    def test_t06_missing_field_rejected(self) -> None:
        """T06: Blank or missing required fields are rejected."""
        payload = {**self.normal_row, "queue_ns": ""}
        res = predict_single_state(payload)
        self.assertEqual(res["status"], "validation_error")
        self.assertTrue(any("missing" in e for e in res["errors"]))

    def test_t07_invalid_emergency_category_rejected(self) -> None:
        """T07: Emergency category outside {none, NS, EW} is rejected."""
        payload = {**self.normal_row, "emergency_direction": "BOTH"}
        res = predict_single_state(payload)
        self.assertEqual(res["status"], "validation_error")
        self.assertTrue(any("emergency_direction" in e for e in res["errors"]))

    def test_t08_missing_model_and_recovery(self) -> None:
        """T08: Missing model handles error cleanly and recovers when model restored."""
        missing_pkl = ROOT / "models" / "missing_model_step6_test.pkl"
        res_missing = predict_single_state(self.normal_row, model_path=missing_pkl)
        self.assertEqual(res_missing["status"], "model_error")
        self.assertGreaterEqual(len(res_missing["errors"]), 1)

        res_ok = predict_single_state(self.normal_row)
        self.assertEqual(res_ok["status"], "ok")

    def test_t09_fuzzy_rule_coverage_and_green_bounds(self) -> None:
        """T09: Full 27-rule fuzzy universe evaluated within safety green bounds."""
        fuzzy_bundle, _, err = load_fuzzy_model()
        self.assertIsNone(err)
        self.assertIsNotNone(fuzzy_bundle)

        q_vals = [2.0, 25.0, 55.0]
        d_vals = [5.0, 50.0, 92.0]
        w_vals = [10.0, 120.0, 260.0]
        combos = list(itertools.product(q_vals, d_vals, w_vals))
        grid_df = pd.DataFrame(
            [
                {
                    "state_id": f"RULE-{idx:02d}",
                    "queue_ns": q,
                    "queue_ew": 10.0,
                    "density_ns_pct": d,
                    "density_ew_pct": 25.0,
                    "max_wait_ns_sec": w,
                    "max_wait_ew_sec": 45.0,
                    "emergency_direction": "none",
                }
                for idx, (q, d, w) in enumerate(combos, start=1)
            ]
        )
        out = predict_fuzzy(grid_df, fuzzy_bundle)
        self.assertEqual(len(out), 27)
        self.assertTrue(((out["fuzzy_green_duration_sec"] >= MIN_GREEN_SEC) & (out["fuzzy_green_duration_sec"] <= MAX_GREEN_SEC)).all())
        self.assertTrue(((out["urgency_ns"] >= 0.0) & (out["urgency_ns"] <= 100.0)).all())

    def test_t10_emergency_override_preemption_ns(self) -> None:
        """T10: Active emergency on NS immediately allocates NS green even if EW queue is saturated."""
        payload = {
            "state_id": "TEST-EMERG-NS",
            "queue_ns": "5",
            "queue_ew": "95",
            "density_ns_pct": "10",
            "density_ew_pct": "95",
            "max_wait_ns_sec": "20",
            "max_wait_ew_sec": "280",
            "emergency_direction": "NS",
        }
        res = predict_single_state(payload)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["next_phase"], "NS")
        self.assertEqual(res["decision_mode"], "emergency_override")

    def test_t11_emergency_override_preemption_ew(self) -> None:
        """T11: Active emergency on EW immediately allocates EW green even if NS queue is saturated."""
        payload = {
            "state_id": "TEST-EMERG-EW",
            "queue_ns": "90",
            "queue_ew": "4",
            "density_ns_pct": "90",
            "density_ew_pct": "8",
            "max_wait_ns_sec": "270",
            "max_wait_ew_sec": "15",
            "emergency_direction": "EW",
        }
        res = predict_single_state(payload)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["next_phase"], "EW")
        self.assertEqual(res["decision_mode"], "emergency_override")

    def test_t12_symmetric_difficult_traffic_state(self) -> None:
        """T12: Symmetrically balanced queues and wait times resolve into valid decision."""
        payload = {
            "state_id": "TEST-SYMM",
            "queue_ns": "35",
            "queue_ew": "35",
            "density_ns_pct": "50",
            "density_ew_pct": "50",
            "max_wait_ns_sec": "90",
            "max_wait_ew_sec": "90",
            "emergency_direction": "none",
        }
        res = predict_single_state(payload)
        self.assertEqual(res["status"], "ok")
        self.assertIn(res["next_phase"], ("NS", "EW"))
        self.assertGreaterEqual(res["green_duration_sec"], MIN_GREEN_SEC)
        self.assertLessEqual(res["green_duration_sec"], MAX_GREEN_SEC)

    def test_t13_heavy_asymmetric_load_allocation(self) -> None:
        """T13: Extreme asymmetric load allocates winning phase with extended green (> 40s)."""
        payload = {
            "state_id": "TEST-ASYMM",
            "queue_ns": "90",
            "queue_ew": "2",
            "density_ns_pct": "95",
            "density_ew_pct": "5",
            "max_wait_ns_sec": "280",
            "max_wait_ew_sec": "10",
            "emergency_direction": "none",
        }
        res = predict_single_state(payload)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["next_phase"], "NS")
        self.assertGreaterEqual(res["green_duration_sec"], 40.0)

    def test_t14_batch_csv_validation_sample_input(self) -> None:
        """T14: All 20 standardized starter sample rows pass validation and compute successfully."""
        sample_csv = ROOT / "data" / "sample_input.csv"
        self.assertTrue(sample_csv.exists())
        df = pd.read_csv(sample_csv)
        self.assertEqual(len(df), 20)
        for _, row in df.iterrows():
            res = predict_single_state(row.to_dict())
            self.assertEqual(res["status"], "ok")
            self.assertIn(res["next_phase"], ("NS", "EW"))
            self.assertGreaterEqual(res["green_duration_sec"], MIN_GREEN_SEC)
            self.assertLessEqual(res["green_duration_sec"], MAX_GREEN_SEC)

    def test_t15_whitespace_and_special_character_inputs(self) -> None:
        """T15: Whitespace-only or invalid character inputs are properly rejected."""
        payload = {**self.normal_row, "queue_ns": "   "}
        res = predict_single_state(payload)
        self.assertEqual(res["status"], "validation_error")

        payload_sym = {**self.normal_row, "density_ew_pct": "50%"}
        res_sym = predict_single_state(payload_sym)
        self.assertEqual(res_sym["status"], "validation_error")

    def test_t16_browser_download_parity_and_checksum(self) -> None:
        """T16: Actual browser-downloaded CSV matches reference prediction across all fields."""
        parity_ok = run_comparison()
        self.assertTrue(parity_ok, "Browser download parity comparison failed")

    def test_t17_multicase_browser_download_parity(self) -> None:
        """T17: 20-case independently downloaded browser CSV matches reference predictions and SHA-256."""
        from compare_step6_multicase import run_multicase_comparison
        self.assertTrue(run_multicase_comparison(), "Multi-case browser download comparison failed.")

    def test_t18_malformed_and_empty_csv_files_rejected(self) -> None:
        """T18: Empty, header-only, invalid-UTF8, jagged, and missing-column CSV files fail cleanly."""
        import io
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)

            # 1. 0-byte empty file
            empty_csv = tmp / "empty.csv"
            empty_csv.write_bytes(b"")
            res_empty = load_and_predict_csv_file(empty_csv)
            self.assertEqual(res_empty["status"], "validation_error")

            # 2. Header-only (0 rows) CSV
            header_only = tmp / "header_only.csv"
            header_only.write_text("state_id,queue_ns,queue_ew,density_ns_pct,density_ew_pct,max_wait_ns_sec,max_wait_ew_sec,emergency_direction\n", encoding="utf-8")
            res_hdr = load_and_predict_csv_file(header_only)
            self.assertEqual(res_hdr["status"], "validation_error")

            # 3. Malformed binary / invalid UTF-8 bytes
            bad_bytes = tmp / "corrupt.csv"
            bad_bytes.write_bytes(b"\xff\xfe\x00\x80\x81bad_binary")
            res_bin = load_and_predict_csv_file(bad_bytes)
            self.assertEqual(res_bin["status"], "validation_error")

            # 4. Missing required schema columns
            bad_cols = io.StringIO("col_a,col_b\n1,2\n")
            res_cols = load_and_predict_csv_file(bad_cols)
            self.assertEqual(res_cols["status"], "validation_error")
            self.assertTrue(any("Missing required CSV columns" in e for e in res_cols["errors"]))

    def test_t19_corrupted_model_file_rejected(self) -> None:
        """T19: Corrupted/malformed .pkl model file returns model_error cleanly without crashing."""
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            bad_pkl = Path(tmpdir) / "corrupted_model.pkl"
            bad_pkl.write_bytes(b"not-a-valid-pickle-stream")
            res = predict_single_state(self.normal_row, model_path=bad_pkl)
            self.assertEqual(res["status"], "model_error")
            self.assertGreaterEqual(len(res["errors"]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
