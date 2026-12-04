# SC04 — Adaptive Traffic Signal Optimization System
## Step 7: Final Documentation and Demonstration Preparation

**Project Code:** SC04 | **Section:** B.Tech CSE(AI), Section 32  
**Author / Team Member:** Aayush Jha  
**Faculty Guide:** Asst. Prof. Bipul Shahi  
**Galgotias University — Soft Computing Capstone 2026**  
**Repository:** https://github.com/Aayush-07-ops/SC04-Adaptive-Traffic-Signal-Optimization-System-Controllers  
**Branch:** step-7-final-documentation  

---

## 0. Technical Review Record (Feedback & Actions)

| Check or gap | Action and evidence | Status |
|---|---|---|
| README still described Step 1 | Updated `README.md` with complete project architecture, Windows quick start, direct dependencies, launch instructions, and verification table. | Done |
| Model bundle nested structure | Updated loader in `src/product_v1_service.py` to extract `fuzzy_bundle` from serialized dict. | PASS |
| Input validation requires recorded check | 19 automated unittest methods pass in 4.467 s (`src/test_step6_validation.py`, incl. malformed-file checks). | PASS |
| CSV prediction parity check | Ran `src/compare_step6_predictions.py` (in-code generation disabled) verifying identical inputs, next phase, green duration, and urgencies. | PASS |
| Multi-case browser-download CSV parity (Step 6 revision) | Merged `step-6-testing` revision (`data/reports/step6_browser_downloaded_multicase.csv`, `src/compare_step6_multicase.py`): 20/20 cases (`TRF-001`–`TRF-020`) and SHA-256 exact match. | PASS |
| Fresh-install reproducibility | Recorded `requirements-step7-runtime.txt` with direct pinned versions; `python -m pip check` verified clean environment in `data/reports/step7_fresh_check.txt`. | PASS |
| Presentation & PDF exports | Prepared matching 8-slide PPTX and PDF in `presentation/` and `docs/`; slide count $\le 8$, under 250 KB. | Files prepared |
| Synthetic data limitation | Recorded synthetic universe assumption in README, reports, and presentation. | Documented |

---

## 1. Project and Team

### 1.1 Problem Statement

Modern fixed-time traffic signals allocate the same green duration to every intersection state regardless of actual queue length, lane density, or driver wait time. During peak hours this causes unnecessary congestion on overloaded approaches while lightly-loaded approaches waste their green phase. Emergency vehicles cannot clear intersections quickly.

This project designs, trains, evaluates, and deploys a **Mamdani Fuzzy Logic Controller** that reads the current traffic state at a two-phase (NS/EW) junction and decides:
1. **Which direction gets the next green phase** (NS or EW).
2. **How long that green phase lasts** (adaptive 10–60 s instead of a rigid 30 s).

### 1.2 Inputs and Outputs

| Input variable | Range | Unit |
|---|---|---|
| NS queue length | 0 – 100 | vehicles |
| EW queue length | 0 – 100 | vehicles |
| NS lane density | 0 – 100 | % |
| EW lane density | 0 – 100 | % |
| NS max wait time | 0 – 300 | seconds |
| EW max wait time | 0 – 300 | seconds |
| Emergency direction | {none, NS, EW} | category |

| Output | Range | Unit |
|---|---|---|
| Next green phase | NS or EW | — |
| Green duration | 10 – 60 | seconds |

### 1.3 Team Members

| Name | Role / Section | Contribution |
|---|---|---|
| **Aayush Jha** | Team Lead (Sec 32) | Mamdani FIS architecture design, membership function tuning, rule formulation (27 urgency + 27 green rules), Product V1 Streamlit application (`app/app.py`), service layer (`src/product_v1_service.py`), and presentation deck. |
| **Harshvardhan Bhakuni** | Member 1 (Sec 32) | 10,000 synthetic traffic scenario generation (`src/generate_scenarios.py`), 5 traffic regimes (normal, difficult, boundary, stress, emergency), and data schema validation rules (`src/validate_data.py`). |
| **Abhinav Mishra** | Member 2 (Sec 32) | Fixed-time alternating baseline controller (`src/baseline.py`), baseline vs fuzzy benchmark analysis (`src/compare_baseline.py`), metric computation (+30.94 pp accuracy gain), and visualization figures (`results/step4/`). |
| **Prem Shankar** | Member 3 (Sec 32) | Comprehensive 19-test automated verification suite (`src/test_step6_validation.py`, incl. malformed-file checks), prediction parity checker (`src/compare_step6_predictions.py`), and 20-case browser download comparison & checksum verification (`src/compare_step6_multicase.py`, `src/test_browser_download_comparison.py`). |
| **Faculty Guide** | Asst. Prof. Bipul Shahi | Faculty mentorship and technical guidance, Galgotias University |

---

## 2. Data and Preparation

### 2.1 Dataset

All 10,000 traffic scenarios are **synthetically generated** via `src/generate_scenarios.py` to cover the full input universe for an isolated academic demonstration. No real-world sensor data is used.

| Split | Rows | Method |
|---|---|---|
| Train | 7,000 | 70% stratified by `scenario_type` (seed 42) |
| Validation | 1,500 | 15% stratified |
| Test | 1,500 | 15% stratified |

### 2.2 Scenario Types

| Scenario type | Count | Description |
|---|---|---|
| normal | 5,000 | Balanced queue / density / wait |
| difficult | 1,500 | NS and EW loads nearly equal |
| boundary | 1,500 | Min or max field values |
| stress | 1,500 | Extreme multi-field load |
| emergency | 500 | Emergency override active |

### 2.3 Validation Rules (`src/validate_data.py`)

Columns checked: presence, numeric type, non-negative queue, density 0–100 %, wait 0–300 s, emergency direction in `{none, NS, EW}`, no duplicate `state_id`. Invalid rows are rejected before any inference call.

---

## 3. Method and Workflow

### 3.1 Approach

**Mamdani Fuzzy Inference System** — chosen because traffic engineering rules are naturally expressed in linguistic terms (heavy queue, long wait, high urgency) and the output requires a continuous, human-interpretable adaptive green duration.

### 3.2 Two-stage FIS Architecture

```
Inputs (NS)                 Stage 1: Urgency FIS        Stage 2: Green-Duration FIS
  queue_ns ─────────────► urgency_ns ─── winner ────► fuzzy_green_duration_sec
  density_ns_pct  (27 rules)              phase
  max_wait_ns_sec                            │
                            Emergency ─── override
Inputs (EW)
  queue_ew ─────────────► urgency_ew
  density_ew_pct  (27 rules)
  max_wait_ew_sec
```

### 3.3 Membership Functions

**Antecedents (each with three terms):**
- `queue`: low [0–22 veh], medium [8–45 veh], high [30–100 veh]
- `density`: low [0–40%], medium [20–80%], high [60–100%]
- `wait`: short [0–90 s], moderate [45–195 s], long [150–300 s]

**Urgency consequent (five terms):** very_low, low, medium, high, very_high (0–100)
**Green consequent (five terms):** very_short, short, medium, long, very_long (10–60 s)

### 3.4 Emergency Override

Before inference, if `emergency_direction != 'none'`, that direction gets immediate green; the FIS is bypassed entirely for the phase decision (100% emergency compliance by design).

### 3.5 Input-to-Result Pipeline

```
Raw UI / CSV input
  → validate_single_input()     ← src/product_v1_service.py
  → check_dataframe()           ← src/validate_data.py
  → load saved FIS              ← models/fuzzy_traffic_controller.pkl
  → emergency override check
  → Stage 1: predict urgency (NS and EW)
  → Stage 2: predict green duration for winner direction
  → clip green to [10, 60] s
  → return phase, green, urgencies, decision_mode, explanation
```

---

## 4. Baseline and Comparison

### 4.1 Fixed-Time Baseline (Step 1)

Alternates NS/EW by row index; emergency direction gets immediate green; green duration always fixed at 30 s regardless of load.

### 4.2 Results on 1,500-Row Test Split (Step 4)

| Metric | Fixed-Time Baseline | **Mamdani Fuzzy** | Improvement |
|---|---|---|---|
| Phase accuracy | 0.5733 | **0.8827** | **+30.9 pp** |
| F1-macro | 0.5732 | **0.8824** | **+30.9 pp** |
| Emergency compliance | 1.0000 | **1.0000** | — (tied) |
| Green bounds OK | 1.0000 | **1.0000** | — (tied) |
| Mean green (s) | 30.00 (rigid) | **33.26 ± 12.00** | Adaptive |
| Green range (s) | 30.00–30.00 | 15.33–54.67 | Extends/reduces as needed |

**Mandatory 20-case sample (TRF-001–020):** baseline 12/20 (60 %) vs fuzzy **20/20 (100 %)**.

### 4.3 Per-Scenario Accuracy

| Scenario | Baseline | Fuzzy | Δ |
|---|---|---|---|
| normal | 0.521 | **0.932** | +41 pp |
| difficult | 0.502 | **0.582** | +8 pp |
| boundary | 0.760 | **0.916** | +16 pp |
| stress | 0.489 | **0.947** | +46 pp |
| emergency | 1.000 | **1.000** | — |

---

## 5. Product V1 — Working Interface

### 5.1 Launch Command

```bash
streamlit run app/app.py
```

Local URL: `http://localhost:8501`

### 5.2 Three Tabs

| Tab | Purpose |
|---|---|
| Signal Plan (Saved Fuzzy Model) | Enter single intersection state → fuzzy controller decision |
| Batch CSV Validation & Inference | Upload or run repo CSV files row-by-row |
| Junction Time-Series Simulation | Interactive queue/phase over time |

### 5.3 Input Validation Examples

| Input | Error displayed | Prediction withheld? |
|---|---|---|
| `queue_ns = ""` | `"queue_ns: value is missing …"` | Yes |
| `queue_ew = "abc"` | `"queue_ew: 'abc' is not a valid number."` | Yes |
| `density_ns_pct = 140` | `"density_ns_pct: 140 % is out of range (allowed: 0 to 100 %)."` | Yes |
| `emergency_direction = "BOTH"` | `"emergency_direction: 'BOTH' is invalid …"` | Yes |
| Missing model file | `"Saved fuzzy controller file not found … Run python src/step3_fuzzy_controller.py"` | Yes (clean error, no crash) |

---

## 6. Testing and Validation (Step 6 Summary)

| Test | Type | Expected | Actual | Status |
|---|---|---|---|---|
| T01 Normal input (`SCN-00773`) | Normal | `phase=NS`, green in [10,60] s | `phase=NS`, `green=26.93 s` | PASS |
| T02 Lower limits (0, 0%, 0 s) | Boundary | Accept, green in [10,60] s | `phase=EW`, `green=43.03 s` | PASS |
| T03 Upper limits (100, 100%, 300 s) | Boundary | Accept, green in [10,60] s | `phase=NS`, `green=54.67 s` | PASS |
| T04 Out-of-range values | Invalid | Reject with range message | Rejected with field-specific messages | PASS |
| T05 Non-numeric input | Invalid | Reject with type message | `"not a valid number"` | PASS |
| T06 Blank required field | Invalid | Reject with missing message | `"value is missing"` | PASS |
| T07 Missing `.pkl` model | Error | Clean `model_error`, no crash | `status=model_error` with instructions | PASS |
| T08 Recovery after model restored | Recovery | Normal prediction resumes | `phase=NS`, `green=26.93 s` | PASS |
| T09 UI-service vs direct Step 3 parity | Parity | 0 mismatches on all fields | 0 mismatches on `SCN-00773` | PASS |
| T10 Emergency override preemption (NS & EW) | Preemption | Immediate green to emergency approach | 100% preemption verified in unit tests | PASS |
| T11 Symmetric difficult traffic states | Stability | Valid winner and bounded green duration | Valid decision within `[10, 60] s` | PASS |
| T12 Heavy asymmetric traffic stress | Load | Extended green allocation ($> 40$ s) | Green = 54.67 s awarded to congested approach | PASS |
| T13 Batch starter sample verification | Batch | All 20 starter rows validate and evaluate | 20/20 rows evaluated without error | PASS |
| T14 Whitespace and format rejection | Format | Reject whitespace-only or symbol inputs | Validation errors returned; prediction withheld | PASS |
| T15 Browser download parity & SHA-256 | Parity | Browser DL file matches reference prediction | Field match & SHA-256 verified (`test_browser_download_comparison.py`) | PASS |
| T16 Multi-case browser download parity (20 cases) | Parity | 20-case DL CSV (`TRF-001`–`TRF-020`) matches reference | 20/20 PASS & exact SHA-256 match (`compare_step6_multicase.py`) | PASS |
| T17 Automated `unittest` suite (19 tests) | Automated | All 19 tests pass (incl. malformed-file checks) | `Ran 19 tests in 4.467s` / `OK` | PASS |

**Run Validation & Comparison tests:**
```bash
python src/compare_step6_predictions.py
python src/compare_step6_multicase.py
python src/test_browser_download_comparison.py
python -m unittest -v src/test_step6_validation.py
```

### 6.2 Demonstration Rehearsal Record (Action 7)

| Case | Action | Expected Behaviour | Rehearsal Observation |
|---|---|---|---|
| **Normal Preset** | Click "Balanced Busy" preset and compute decision | Phase NS or EW selected, green duration 10–60 s, urgency bars rendered | Phase NS selected, green = 37.45 s, NS urgency = 68.2, EW urgency = 58.1. Instant response (< 0.1 s). |
| **Upper Boundary** | Set queues=100, densities=100%, waits=300 s | Accept valid edge inputs; clamp green $\le 60$ s | Accepted without error; Phase NS selected with max green = 54.67 s. |
| **Invalid Input** | Set `density_ns_pct = 140` | Reject immediately with specific range error; withhold prediction | Range warning displayed: `"density_ns_pct: 140 % is out of range"`. No model prediction triggered. |
| **CSV Download** | Click "Download this result as CSV" button | Streamlit triggers download of single-row prediction CSV | Download file generated with matching input and output columns. |
| **Batch CSV** | Switch to Tab 2 and run `data/sample_input.csv` | Batch process all 20 rows; show summary and table | 20/20 rows validated and evaluated successfully. |

---

## 7. Results, Limitations and Next Work

### 7.1 Key Results

- Mamdani fuzzy controller achieves **88.3 % phase accuracy** vs **57.3 %** for the rigid fixed-time baseline (a **+30.9 pp** improvement).
- **100 % emergency compliance** in both methods by design.
- Green duration adapts from **15.3 s** (quiet EW) to **54.7 s** (stressed NS), vs a fixed **30 s** baseline.
- All **27 input-universe corners** (low/medium/high for each of queue, density, wait) produce green durations strictly within **[10, 60] s**.

### 7.2 Known Limitations

1. **Synthetic data only** — all 10,000 scenarios are computer-generated; no real-world sensor data was used. Accuracy figures may not transfer to real traffic.
2. **Isolated two-phase junction** — the model handles one NS/EW intersection with no pedestrian phases, turning movements, or multi-intersection coordination.
3. **Difficult scenarios have lower accuracy (+8 pp)** — when NS and EW loads are nearly equal the reference-priority formula is itself ambiguous, limiting the ceiling for improvement.
4. **No hardware integration** — the Product V1 Streamlit app reads typed values; it does not connect to inductive loops, cameras, or physical signal controllers.
5. **No field safety certification** — this is an academic prototype and must not be used in a real traffic system.

### 7.3 Potential Next Steps

- Replace synthetic data with real sensor recordings and re-evaluate.
- Extend to 4-phase (N, S, E, W) or multi-intersection coordination.
- Implement a pedestrian crossing phase and left-turn arrows.
- Explore Neural Fuzzy or Genetic Fuzzy optimisation for rule weight tuning.
- Connect to a hardware-in-the-loop simulation (e.g., SUMO) for realistic testing.

---

## 8. Evidence Files Summary

| File | Description |
|---|---|
| `src/step3_fuzzy_controller.py` | Mamdani FIS design, training, and evaluation |
| `models/fuzzy_traffic_controller.pkl` | Saved FIS bundle (Step 3) |
| `models/fuzzy_controller_metadata.json` | Accuracy, compliance, and green-duration metrics |
| `src/compare_baseline.py` | Step 4 baseline vs fuzzy comparison |
| `results/step4/step4_comparison_metrics.csv` | Full metric table |
| `results/step4/step4_comparison_bar.png` | Key metrics grouped bar chart |
| `results/step4/step4_green_duration_comparison.png` | Green duration distribution |
| `results/step4/step4_phase_accuracy_by_scenario.png` | Per-scenario accuracy bars |
| `app/app.py` | Product V1 Streamlit interface |
| `src/product_v1_service.py` | Validation, model loading, and inference service |
| `results/step5/step5_test_evidence.csv` | 17 Step 5 checks (all PASS) |
| `results/step5/step5_ui_normal.png` | Normal preset screenshot |
| `results/step5/step5_ui_invalid.png` | Invalid input validation screenshot |
| `results/step5/step5_ui_batch.png` | Batch CSV inference screenshot |
| `src/compare_step6_predictions.py` | Step 6 CSV parity comparison (in-code generation disabled) |
| `src/compare_step6_multicase.py` | Step 6 20-case browser-download parity & SHA-256 audit |
| `data/reports/step6_browser_downloaded_multicase.csv` | Real 20-case browser-downloaded CSV (`TRF-001`–`TRF-020`) |
| `src/test_step6_validation.py` | Step 6 unittest suite (19 tests, incl. malformed-file checks) |
| `data/reports/step7_fresh_check.txt` | Fresh Step 7 check & 17-test execution log |
| `docs/STEP-6.md` | Step 6 test evidence and report |
| `docs/STEP-7.md` | This final report |
| `docs/SC04_Presentation.pdf` | PDF export of the 8-slide PPTX |

---

## 9. How to Reproduce Everything

```bash
# Step 2: generate and validate scenarios
python src/generate_scenarios.py

# Step 3: train and save Mamdani FIS (takes ~2-5 min on 10,000 rows)
python src/step3_fuzzy_controller.py

# Step 4: compare baseline vs fuzzy on test split
python src/compare_baseline.py

# Step 5: launch Product V1 Streamlit interface
streamlit run app/app.py

# Step 6: run all validation checks
python src/compare_step6_predictions.py
python -m unittest -v src/test_step6_validation.py
```

---

*SC04 — Adaptive Traffic Signal Optimization System | Soft Computing Capstone 2026 | Galgotias University*
