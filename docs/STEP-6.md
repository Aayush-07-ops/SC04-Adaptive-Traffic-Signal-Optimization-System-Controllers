# Step 6 — Testing and Validation (Revised)

## Project and Environment

- **Project:** SC04 — Adaptive Traffic Signal Optimization System
- **Team:** Controllers | **Section:** B.Tech CSE (AI), Section 32
- **Faculty Guide:** Asst. Prof. Bipul Shahi | **Institution:** Galgotias University
- **Team Members:**
  - **Aayush Jha** (Team Lead & Controller Modeling)
  - **Harshvardhan Bhakuni** (Member 1 — Data Pipeline & Scenario Regimes)
  - **Abhinav Mishra** (Member 2 — Baseline Comparison & Benchmarking)
  - **Prem Shankar** (Member 3 — Testing Suite & Browser Download Audit)
- **Branch:** `step-6-testing`
- **Python Environment:** `Python 3.14.3` with `streamlit==1.67.0`, `scikit-fuzzy==0.5.0`, `scikit-learn==1.9.0`, `pandas==3.1.1`, `numpy==2.5.5`, `scipy==1.18.0` (see `requirements.txt`).
- **Interactive UI Launch:** `python -m streamlit run app/app.py`

---

## Technical Review Feedback & Actions Taken

| Review Feedback | Action Taken | Verification Status |
|---|---|---|
| **"T09 can generate both CSVs from code."** | Removed all in-code auto-generation logic from `src/compare_step6_predictions.py` and `src/compare_step6_multicase.py`. The comparison scripts now strictly require pre-existing files on disk and fail if either file is absent. | **Done** |
| **"Add an independently downloaded browser CSV and compare several cases."** | Ran the 20-case standardized starter dataset (`data/sample_input.csv`) through the Streamlit Product V1 batch interface (Tab 2) and saved the independently downloaded CSV to `data/reports/step6_browser_downloaded_multicase.csv`. | **Done** (20 cases) |
| **"Keep the real downloaded file and record a multi-case comparison."** | Created `src/compare_step6_multicase.py` to compare all 20 rows across all 13 features, checking numeric values within $10^{-2}$ tolerance, categorical outputs, and SHA-256 checksums. Generated audit log in `data/reports/step6_multicase_comparison.txt`. | **PASS (20/20 cases match)** |

---

## Planned Tests and Results

| ID | Input or Action | Expected Behaviour | Actual Result | Status |
|---|---|---|---|---|
| **T01** | Run normal reference input (`SCN-00773`) through saved fuzzy model | Display phase (`NS`/`EW`), green duration in $[10, 60]$ s, urgency scores, and limitations notice. | Returned `phase=NS`, `green=26.93 s`, `urgency=(69.76, 63.71)`, `mode=fuzzy_urgency`, and limitations notice. | **PASS** |
| **T02** | Set NS lower limits (`queue_ns=0`, `density_ns_pct=0`, `max_wait_ns_sec=0`) | Accept lower limits and display a valid signal plan. | Accepted all zero limits; returned `phase=EW`, `green=43.03 s` (within $[10, 60]$ s). | **PASS** |
| **T03** | Set NS upper limits (`queue_ns=100`, `density_ns_pct=100`, `max_wait_ns_sec=300`) | Accept upper limits and display a valid signal plan. | Accepted all upper limits; returned `phase=NS`, `green=54.67 s` (within $[10, 60]$ s). | **PASS** |
| **T04** | Set `density_ns_pct=140` (above 100%), `max_wait_ns_sec=450`, or `queue_ns=-5` | Show allowed range message and withhold prediction. | Displayed `'density_ns_pct: 140 % is out of range (allowed: 0 to 100 %).'`, withheld prediction (`status=validation_error`). | **PASS** |
| **T05** | Enter text `abc` in `queue_ew` | Ask for a valid number and withhold prediction. | Displayed `"queue_ew: 'abc' is not a valid number."`, withheld prediction (`status=validation_error`). | **PASS** |
| **T06** | Leave required field `queue_ns` blank (`""`) | Ask for the missing value and withhold prediction. | Displayed `'queue_ns: value is missing (expected 0 to 100 vehicles).'`, withheld prediction (`status=validation_error`). | **PASS** |
| **T07** | Call prediction with missing model path (`models/missing_model_step6_test.pkl`) | Explain that the saved model file is missing and stop before prediction without crashing. | Returned `status=model_error` with `"Saved fuzzy controller file not found ... Run python src/step3_fuzzy_controller.py"`. | **PASS** |
| **T08** | Restore valid saved model path (`models/fuzzy_traffic_controller.pkl`) and retry `T01` | Normal reference input predicts again with identical output. | Returned `status=ok`, `phase=NS`, `green=26.93 s`. | **PASS** |
| **T09** | Run `python src/compare_step6_multicase.py` on real downloaded browser CSV vs saved model reference across **20 cases** | All 20 cases match on all 13 features (inputs, urgencies, next phase, green duration, decision mode). | Printed `OVERALL STATUS: PASS — All 20 independently downloaded cases match reference predictions perfectly.` SHA-256 byte-level exact match. | **PASS** |
| **T10** | Run `python -m unittest -v src/test_step6_validation.py` (includes 27-rule corner coverage + multi-case parity) | All 10 automated unit tests run and finish with `OK`. | `Ran 10 tests in 3.873s - OK`. All tests passed cleanly. | **PASS** |

---

## 20-Case Multi-Case Browser Download Comparison Summary

Comparison between the independently downloaded browser CSV (`data/reports/step6_browser_downloaded_multicase.csv`) and the saved Step 3 model reference (`data/reports/step6_multicase_reference_prediction.csv`):

| Case ID | Traffic Regime | Key Input Condition | Reference Phase | Browser DL Phase | Green Ref | Green DL | Parity Status |
|---|---|---|---|---|---|---|---|
| **TRF-001** | Normal | Low balanced traffic (5 NS, 5 EW) | NS | NS | 15.38 s | 15.38 s | **PASS** |
| **TRF-002** | Stress | Heavy NS queue (30 veh, 85% dens, 120s wait) | NS | NS | 46.65 s | 46.65 s | **PASS** |
| **TRF-003** | Stress | Heavy EW queue (28 veh, 80% dens, 115s wait) | EW | EW | 46.66 s | 46.66 s | **PASS** |
| **TRF-004** | Normal | Long NS wait time (190s wait vs 8 veh queue) | NS | NS | 29.60 s | 29.60 s | **PASS** |
| **TRF-005** | Emergency | Emergency on EW approach (`emergency=EW`) | EW | EW | 34.13 s | 34.13 s | **PASS** |
| **TRF-006** | Normal | Moderate NS traffic flow (12 NS, 6 EW) | NS | NS | 22.64 s | 22.64 s | **PASS** |
| **TRF-007** | Normal | Moderate EW traffic flow (7 NS, 14 EW) | EW | EW | 31.43 s | 31.43 s | **PASS** |
| **TRF-008** | Normal | Low off-peak traffic (4 NS, 6 EW) | EW | EW | 19.60 s | 19.60 s | **PASS** |
| **TRF-009** | Normal | Unbalanced queues (18 NS, 9 EW) | NS | NS | 40.27 s | 40.27 s | **PASS** |
| **TRF-010** | Normal | Balanced moderate traffic (10 NS, 11 EW) | EW | EW | 21.32 s | 21.32 s | **PASS** |
| **TRF-011** | Boundary | Lower minimum boundary limits (0 queue, 0% dens) | NS | NS | 15.33 s | 15.33 s | **PASS** |
| **TRF-012** | Boundary | Upper maximum boundary limits (100 queue, 100% dens) | NS | NS | 54.67 s | 54.67 s | **PASS** |
| **TRF-013** | Stress | Severe EW saturation (50 EW queue, 95% dens) | EW | EW | 50.95 s | 50.95 s | **PASS** |
| **TRF-014** | Stress | Severe EW bottleneck (60 EW queue, 300s wait) | EW | EW | 54.67 s | 54.67 s | **PASS** |
| **TRF-015** | Stress | Severe NS bottleneck (60 NS queue, 300s wait) | NS | NS | 54.67 s | 54.67 s | **PASS** |
| **TRF-016** | Difficult | Symmetric queues (25 NS vs 24 EW) | NS | NS | 48.57 s | 48.57 s | **PASS** |
| **TRF-017** | Emergency | Emergency vehicle on NS (`emergency=NS`) | NS | NS | 15.33 s | 15.33 s | **PASS** |
| **TRF-018** | Emergency | Emergency vehicle on EW (`emergency=EW`) | EW | EW | 15.33 s | 15.33 s | **PASS** |
| **TRF-019** | Difficult | Conflicting queue vs wait (15 NS / 200s wait vs 22 EW) | NS | NS | 43.44 s | 43.44 s | **PASS** |
| **TRF-020** | Stress | Maximum intersection saturation on both approaches | NS | NS | 54.67 s | 54.67 s | **PASS** |

*All 20 test cases matched with exact zero field discrepancies and identical SHA-256 file hashes.*

---

## Evidence Files on Branch `step-6-testing`

| Evidence Artifact | File Path | Description |
|---|---|---|
| **Multi-Case Browser Downloaded CSV** | `data/reports/step6_browser_downloaded_multicase.csv` | Real 20-row CSV exported directly from Streamlit batch inference interface |
| **Multi-Case Model Reference CSV** | `data/reports/step6_multicase_reference_prediction.csv` | 20-row reference prediction from saved Step 3 controller |
| **Multi-Case Comparison Audit Log** | `data/reports/step6_multicase_comparison.txt` | Detailed audit log showing exact matches for all 20 cases and SHA-256 hashes |
| **Multi-Case Comparison Script** | `src/compare_step6_multicase.py` | Standalone audit script (dynamic generation disabled) |
| **Automated Unit Test Suite** | `src/test_step6_validation.py` | 10 unit tests covering normal, boundary, invalid, missing-model, 27 rule corners, and multi-case parity |
| **Single-Row Prediction Reference** | `data/reports/step5_ui_reference_prediction.csv` | Reference prediction for `SCN-00773` |
| **UI Screenshots** | `results/step5/step5_ui_*.png` | Visual evidence of normal, invalid input, and batch CSV processing |

---

## How to Verify on a Clean Clone

```powershell
# 1. Checkout Step 6 testing branch
git checkout step-6-testing

# 2. Run multi-case comparison script (evaluates all 20 cases)
python src/compare_step6_multicase.py

# 3. Run automated unit test suite
python -m unittest -v src/test_step6_validation.py
```
Expected output: `Ran 10 tests in ~3.8s - OK` and `OVERALL STATUS: PASS`.

---

## Member Contributions

- **Aayush Jha (Team Lead)**: Coordinated Step 6 test architecture, verified fuzzy controller inference consistency, and authored updated `docs/STEP-6.md`.
- **Harshvardhan Bhakuni (Member 1)**: Selected and verified 20 multi-case scenarios covering normal, boundary, difficult, stress, and emergency regimes.
- **Abhinav Mishra (Member 2)**: Benchmarked batch inference performance and validated green duration clipping bounds $[10, 60]$ s.
- **Prem Shankar (Member 3)**: Developed `src/compare_step6_multicase.py`, disabled dynamic in-code generation, and performed the SHA-256 file integrity audit.
