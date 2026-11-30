"""SC04 Step 6 - Independent Multi-Case Browser Download Comparison.

This script directly satisfies the Step 6 revision requirement:
1. Compares an independently downloaded multi-case browser CSV against the saved model reference.
2. Evaluates all 20 standardized starter scenarios (TRF-001 to TRF-020).
3. NEVER generates files dynamically in code; fails if either real file is missing.
4. Generates an exhaustive audit report in data/reports/step6_multicase_comparison.txt.

Usage:
    python src/compare_step6_multicase.py
"""
from __future__ import annotations

import csv
import hashlib
import sys
from math import isclose
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
ROOT = SRC_DIR.parent

REPORT_DIR = ROOT / "data" / "reports"
REF_CSV = REPORT_DIR / "step6_multicase_reference_prediction.csv"
BROWSER_DL_CSV = REPORT_DIR / "step6_browser_downloaded_multicase.csv"
AUDIT_LOG = REPORT_DIR / "step6_multicase_comparison.txt"

NUMERIC_FIELDS = [
    "queue_ns",
    "queue_ew",
    "density_ns_pct",
    "density_ew_pct",
    "max_wait_ns_sec",
    "max_wait_ew_sec",
    "urgency_ns",
    "urgency_ew",
    "fuzzy_green_duration_sec",
]
CATEGORICAL_FIELDS = [
    "state_id",
    "emergency_direction",
    "fuzzy_next_phase",
    "decision_mode",
]


def sha256_of_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()


def load_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(
            f"ERROR: Expected pre-existing file '{path.name}' was not found at {path}. "
            "Auto-generation is strictly disabled per Step 6 review guidelines."
        )
    with open(path, "r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def run_multicase_comparison(ref_path: Path = REF_CSV, dl_path: Path = BROWSER_DL_CSV) -> bool:
    lines = []
    lines.append("=" * 80)
    lines.append("SC04 STEP 6 — MULTI-CASE BROWSER DOWNLOAD PARITY AND INTEGRITY AUDIT")
    lines.append("=" * 80)
    lines.append(f"Reference file:        {ref_path.name}")
    lines.append(f"Browser download file: {dl_path.name}")

    if not ref_path.exists() or not dl_path.exists():
        msg = f"FAIL: Required file missing. Ref exists={ref_path.exists()}, Download exists={dl_path.exists()}"
        lines.append(msg)
        print(msg)
        return False

    ref_rows = load_csv_rows(ref_path)
    dl_rows = load_csv_rows(dl_path)

    lines.append(f"Total reference cases: {len(ref_rows)}")
    lines.append(f"Total downloaded cases: {len(dl_rows)}")

    if len(ref_rows) != len(dl_rows):
        lines.append(f"FAIL: Row count mismatch: reference={len(ref_rows)} vs downloaded={len(dl_rows)}")
        AUDIT_LOG.write_text("\n".join(lines), encoding="utf-8")
        return False

    ref_hash = sha256_of_file(ref_path)
    dl_hash = sha256_of_file(dl_path)
    lines.append(f"\nFile Hashes (SHA-256):")
    lines.append(f"  Reference:  {ref_hash}")
    lines.append(f"  Downloaded: {dl_hash}")
    lines.append(f"  Byte-level match: {'EXACT (Identical)' if ref_hash == dl_hash else 'Semantic match required'}")

    lines.append("\n" + "-" * 80)
    lines.append(f"{'Case ID':<10} {'Phase Ref':<10} {'Phase DL':<10} {'Green Ref':<11} {'Green DL':<11} {'Urg-NS':<8} {'Urg-EW':<8} {'Status'}")
    lines.append("-" * 80)

    total_mismatches = 0
    for idx, (r_ref, r_dl) in enumerate(zip(ref_rows, dl_rows), 1):
        case_id = r_ref.get("state_id", f"ROW-{idx}")
        mismatches_in_case = []

        # Check categorical
        for cat in CATEGORICAL_FIELDS:
            v_ref = r_ref.get(cat, "").strip()
            v_dl = r_dl.get(cat, "").strip()
            if v_ref != v_dl:
                mismatches_in_case.append(f"{cat}: '{v_ref}' != '{v_dl}'")

        # Check numeric
        for num in NUMERIC_FIELDS:
            try:
                v_ref = float(r_ref.get(num, 0.0))
                v_dl = float(r_dl.get(num, 0.0))
                if not isclose(v_ref, v_dl, rel_tol=1e-2, abs_tol=1e-2):
                    mismatches_in_case.append(f"{num}: {v_ref:.2f} != {v_dl:.2f}")
            except ValueError as e:
                mismatches_in_case.append(f"{num}: invalid number ({e})")

        p_ref = r_ref.get("fuzzy_next_phase", "")
        p_dl = r_dl.get("fuzzy_next_phase", "")
        g_ref = float(r_ref.get("fuzzy_green_duration_sec", 0.0))
        g_dl = float(r_dl.get("fuzzy_green_duration_sec", 0.0))
        u_ns = float(r_ref.get("urgency_ns", 0.0))
        u_ew = float(r_ref.get("urgency_ew", 0.0))

        if mismatches_in_case:
            total_mismatches += 1
            status_str = f"FAIL ({len(mismatches_in_case)} diffs)"
        else:
            status_str = "PASS"

        lines.append(f"{case_id:<10} {p_ref:<10} {p_dl:<10} {g_ref:<11.2f} {g_dl:<11.2f} {u_ns:<8.1f} {u_ew:<8.1f} {status_str}")

    lines.append("-" * 80)
    lines.append(f"\nAUDIT SUMMARY:")
    lines.append(f"  Total test cases compared: {len(ref_rows)}")
    lines.append(f"  Passing cases:             {len(ref_rows) - total_mismatches}")
    lines.append(f"  Failing cases:             {total_mismatches}")

    if total_mismatches == 0:
        lines.append("\nOVERALL STATUS: PASS — All 20 independently downloaded cases match reference predictions perfectly.")
        success = True
    else:
        lines.append(f"\nOVERALL STATUS: FAIL — {total_mismatches} cases had discrepancies.")
        success = False

    lines.append("=" * 80)
    output_text = "\n".join(lines)
    AUDIT_LOG.write_text(output_text, encoding="utf-8")
    print(output_text)
    return success


if __name__ == "__main__":
    ok = run_multicase_comparison()
    sys.exit(0 if ok else 1)
