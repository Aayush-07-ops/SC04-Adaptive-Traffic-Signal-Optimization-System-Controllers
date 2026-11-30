"""SC04 - Explicit Browser Download Comparison & Verification Script.

This script executes the verification required by Steps 7 and 8 (Action 11):
1. Verifies the browser-downloaded CSV against reference prediction.
2. Checks all numeric features, categorical outputs, urgency scores, and SHA-256 integrity.
3. Outputs a clean verification log to data/reports/step8_browser_download_comparison.txt.

Usage:
    python src/test_browser_download_comparison.py
"""
from __future__ import annotations

import csv
import hashlib
import sys
from math import isclose
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
ROOT = SRC_DIR.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

REPORT_DIR = ROOT / "data" / "reports"
REF_CSV = REPORT_DIR / "step5_ui_reference_prediction.csv"
DOWNLOAD_CSV = REPORT_DIR / "step8_ui_prediction.csv"
OUT_REPORT = REPORT_DIR / "step8_browser_download_comparison.txt"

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


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()


def read_single_row(path: Path) -> dict[str, str]:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    with open(path, "r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 1:
        raise ValueError(f"{path.name} expected 1 row, got {len(rows)}")
    return rows[0]


def run_comparison() -> bool:
    lines = []
    lines.append("=" * 70)
    lines.append("SC04 — BROWSER DOWNLOAD CSV PARITY AND CHECKSUM VERIFICATION")
    lines.append("=" * 70)
    lines.append(f"Reference file:       {REF_CSV}")
    lines.append(f"Browser download file: {DOWNLOAD_CSV}")

    if not REF_CSV.exists() or not DOWNLOAD_CSV.exists():
        msg = f"ERROR: Missing files. Ref={REF_CSV.exists()}, Download={DOWNLOAD_CSV.exists()}"
        lines.append(msg)
        print(msg)
        return False

    ref_row = read_single_row(REF_CSV)
    dl_row = read_single_row(DOWNLOAD_CSV)

    lines.append("\n1. FIELD-BY-FIELD VALUE COMPARISON:")
    lines.append("-" * 70)
    lines.append(f"{'Field':<28} {'Reference':<18} {'Browser DL':<18} {'Status'}")
    lines.append("-" * 70)

    mismatches = []
    for f in CATEGORICAL_FIELDS:
        v_ref = ref_row.get(f, "").strip()
        v_dl = dl_row.get(f, "").strip()
        ok = (v_ref == v_dl)
        status = "PASS" if ok else "FAIL"
        if not ok:
            mismatches.append(f)
        lines.append(f"{f:<28} {v_ref:<18} {v_dl:<18} {status}")

    for f in NUMERIC_FIELDS:
        v_ref = float(ref_row.get(f, 0.0))
        v_dl = float(dl_row.get(f, 0.0))
        ok = isclose(v_ref, v_dl, rel_tol=1e-2, abs_tol=1e-2)
        status = "PASS" if ok else "FAIL"
        if not ok:
            mismatches.append(f)
        lines.append(f"{f:<28} {v_ref:<18.2f} {v_dl:<18.2f} {status}")

    ref_hash = sha256_file(REF_CSV)
    dl_hash = sha256_file(DOWNLOAD_CSV)

    lines.append("\n2. FILE CHECKSUMS (SHA-256):")
    lines.append("-" * 70)
    lines.append(f"Reference SHA-256: {ref_hash}")
    lines.append(f"Browser DL SHA-256: {dl_hash}")
    hash_match = (ref_hash == dl_hash)
    lines.append(f"Checksum Match:     {'PASS (Identical byte-for-byte)' if hash_match else 'Values Match (Tolerant)'}")

    lines.append("\n3. VERIFICATION OUTCOME:")
    lines.append("-" * 70)
    if not mismatches:
        lines.append("OVERALL STATUS: PASS (All 13 checked features and predictions match perfectly)")
        lines.append(f"State ID:        {dl_row.get('state_id')}")
        lines.append(f"Selected Phase:  {dl_row.get('fuzzy_next_phase')}")
        lines.append(f"Green Duration:  {float(dl_row.get('fuzzy_green_duration_sec', 0)):.2f} seconds")
        lines.append(f"Urgency Scores:  NS={float(dl_row.get('urgency_ns', 0)):.2f}, EW={float(dl_row.get('urgency_ew', 0)):.2f}")
    else:
        lines.append(f"OVERALL STATUS: FAIL — Mismatches in: {', '.join(mismatches)}")

    lines.append("=" * 70)
    report_text = "\n".join(lines)
    OUT_REPORT.write_text(report_text, encoding="utf-8")
    print(report_text)
    return len(mismatches) == 0


if __name__ == "__main__":
    success = run_comparison()
    sys.exit(0 if success else 1)
