# SC04 — Adaptive Traffic Signal Optimization System
# Final Project Report

**Project Code:** SC04 | **Section:** B.Tech CSE (AI), Section 32  
**Project Title:** Adaptive Traffic Signal Optimization System using Mamdani Fuzzy Logic Controller  
**Team Name:** Controllers  
**Team Members:**  
- **Aayush Jha** (Team Lead)  
- **Harshvardhan Bhakuni** (Member 1)  
- **Abhinav Mishra** (Member 2)  
- **Prem Shankar** (Member 3)  
**Faculty Guide:** Asst. Prof. Bipul Shahi  
**Institution:** Galgotias University — School of Computing Science and Engineering  
**Course:** Soft Computing Capstone Project (2026)  
**Repository:** https://github.com/Aayush-07-ops/SC04-Adaptive-Traffic-Signal-Optimization-System-Controllers  
**Branch:** step-7-final-report / step-8-final-demo  

---

## Executive Summary

Traditional traffic signals operate on fixed-time intervals (typically 30 seconds green per direction) regardless of actual real-time vehicle demand. During peak traffic hours or fluctuating flow conditions, this causes severe delays on congested approaches while lightly loaded or empty approaches waste green cycle time. Furthermore, conventional fixed-time controllers cannot dynamically adapt or prioritize emergency vehicles (ambulances, fire engines, police units) in real time.

This project designs, trains, evaluates, validates, and deploys **SC04: Adaptive Traffic Signal Optimization System**, a two-phase (North-South / East-West) intersection signal controller based on a **two-stage Mamdani Fuzzy Inference System (FIS)**.
- **Stage 1 (Urgency Computation):** 27 Mamdani fuzzy rules evaluate queue length, lane density, and driver wait time for each approach to determine continuous directional urgency scores $\in [0, 100]$.
- **Emergency Priority Override:** Any active emergency vehicle triggers immediate green phase allocation in simulation with 100% compliance.
- **Stage 2 (Green Duration Adaptation):** 27 Mamdani fuzzy rules map competing traffic pressures into continuous, adaptive green durations strictly bounded within $[10, 60]$ seconds.

On an independently evaluated 1,500-scenario test split (from a 10,000-scenario synthetic universe):
- **Phase Allocation Accuracy:** **88.27%** vs **57.33%** for fixed-time baseline (**+30.94 percentage points** improvement).
- **Macro F1-Score:** **0.8824** vs **0.5732** (**+30.92 percentage points**).
- **Emergency Compliance:** **100.0%** for both systems by design.
- **Green Duration Bounds:** **100.0%** compliant within safety bounds $[10, 60]$ seconds.
- **Green Adaptation Range:** 15.33 s (light traffic) to 54.67 s (saturated congestion) with mean $33.26 \pm 12.00$ s, eliminating wasteful green intervals.
- **Product V1 Application:** Complete Streamlit web interface with single-state signal planning, batch CSV validation (including malformed-file checks) and inference, and real-time junction simulation. 17/17 Product V1 verification checks passed, and 19/19 automated unittest test cases passed in 4.467 seconds (including 20-case browser-download CSV parity).

---

## 1. Problem and Intended User

### 1.1 The Urban Traffic Congestion Problem
Fixed-time traffic controllers use predetermined timing cycles designed for average historic conditions. Consequently:
1. Heavily congested lanes experience long waiting queues while opposing clear lanes display empty green lights.
2. Intermittent traffic bursts cause queue spillover into upstream road networks.
3. Emergency vehicles are frequently trapped behind stationary queues at red signals.

### 1.2 The Decision Supported
At the end of every signal phase, the controller must make two continuous operational decisions:
1. **Next Green Phase:** Which direction (NS or EW) should receive the next green light?
2. **Green Extension / Duration:** Exactly how many seconds (between 10 s and 60 s) should this green phase remain active before re-evaluating?

### 1.3 Intended User and Operational Scope
The system is built as a decision-support and supervisory control engine for:
- Municipal traffic management centers and intelligent transportation engineers.
- Academic and simulation-based evaluation of adaptive signal policies.
- Automated micro-controller dispatch units at signalized isolated intersections.

---

## 2. Inputs, Outputs, and Data Pipeline

### 2.1 Seven Input Features
The controller ingests 7 sensor-derived measurements:

| Feature Name | Data Type | Permissible Range | Unit | Semantic Description |
|---|---|---|---|---|
| `queue_ns` | Float | $[0, 100]$ | vehicles | Standing queue length on North-South approach |
| `queue_ew` | Float | $[0, 100]$ | vehicles | Standing queue length on East-West approach |
| `density_ns_pct` | Float | $[0, 100]$ | % | Spatial occupancy/density of North-South approach lane |
| `density_ew_pct` | Float | $[0, 100]$ | % | Spatial occupancy/density of East-West approach lane |
| `max_wait_ns_sec`| Float | $[0, 300]$ | seconds | Maximum waiting time of lead vehicle on NS approach |
| `max_wait_ew_sec`| Float | $[0, 300]$ | seconds | Maximum waiting time of lead vehicle on EW approach |
| `emergency_direction` | Categorical | `none`, `NS`, `EW` | enum | Detected emergency vehicle priority request |

### 2.2 Output Variables
| Output Name | Data Type | Range | Unit | Semantic Description |
|---|---|---|---|---|
| `fuzzy_next_phase` | Categorical | `NS`, `EW` | enum | Selected direction receiving the green signal |
| `fuzzy_green_duration_sec` | Float | $[10.0, 60.0]$ | seconds | Adaptive duration of the allocated green light |
| `urgency_ns` | Float | $[0.0, 100.0]$ | score | Continuous urgency metric computed for NS approach |
| `urgency_ew` | Float | $[0.0, 100.0]$ | score | Continuous urgency metric computed for EW approach |

### 2.3 Synthetic Dataset Universe (10,000 Scenarios)
All 10,000 scenarios were generated via reproducible stratified stochastic modeling (`src/generate_scenarios.py`, seed=42) covering 5 operational traffic regimes:
1. **Normal (5,000 scenarios, 50%):** Typical daily operating traffic with moderate queues and wait times.
2. **Difficult (1,500 scenarios, 15%):** Closely balanced queues and wait times between NS and EW approaches, testing boundary discrimination.
3. **Boundary (1,500 scenarios, 15%):** Sensor limits and corner values (0 queue, 100% density, 300 s wait).
4. **Stress (1,500 scenarios, 15%):** Saturated multi-lane bottleneck traffic requiring maximum green extension.
5. **Emergency (500 scenarios, 5%):** Stochastic presence of active emergency vehicles on either NS or EW.

### 2.4 Data Split and Isolation
The dataset was partitioned using stratified random splitting:
- **Training Set:** 7,000 scenarios (70%)
- **Validation Set:** 1,500 scenarios (15%)
- **Test Set (Held-out):** 1,500 scenarios (15%)

*Integrity Confirmation:* Zero data leakage occurred between splits. Membership functions and rule bases were derived using traffic engineering domain principles and verified against the training split. Evaluation metrics were strictly computed on the isolated 1,500-sample test split.

---

## 3. Method and Soft Computing Architecture

### 3.1 Why Mamdani Fuzzy Inference System?
Traffic flow dynamics involve continuous uncertainty, non-linear human driver reactions, and conflicting priorities (e.g., shorter queue with longer wait time vs longer queue with shorter wait time). A Mamdani FIS provides:
- Human-interpretable if-then rules directly matching traffic engineering guidelines.
- Continuous, smooth control surfaces without abrupt switching artifacts.
- Deterministic safety clipping and absolute emergency vehicle preemption.

### 3.2 Two-Stage Fuzzy Inference Architecture
```
                  ┌──────────────────────────────────────────────┐
                  │                 7 INPUTS                     │
                  │  (queue_ns, queue_ew, density_ns,            │
                  │   density_ew, wait_ns, wait_ew, emergency)   │
                  └──────────────────────┬───────────────────────┘
                                         │
                         Is emergency_direction != 'none'?
                                ├─── YES ───► Immediate Emergency Phase Allocation
                                │             (100% Simulated Override)
                                └─── NO  ───► STAGE 1: Urgency Fuzzy Systems
                                                  │
                   ┌──────────────────────────────┴──────────────────────────────┐
                   │                                                             │
        NS Urgency FIS (27 rules)                                     EW Urgency FIS (27 rules)
        Antecedents: queue, density, wait                             Antecedents: queue, density, wait
        Consequent: urgency_ns [0-100]                                Consequent: urgency_ew [0-100]
                   │                                                             │
                   └──────────────────────────────┬──────────────────────────────┘
                                                  │
                                       Compare Urgency Scores
                                        (Next Phase Winner)
                                                  │
                                                  ▼
                                      STAGE 2: Green-Duration FIS
                                       Antecedents: Winner Urgency,
                                                    Loser Urgency,
                                                    Max Wait Time
                                       Consequent: green_duration [10-60 s]
                                                  │
                                                  ▼
                                      OUTPUT DECISION & EXPLANATION
```

### 3.3 Fuzzy Sets and Membership Functions
- **Queue Length ($[0, 100]$):**
  - Low: Triangular $(0, 0, 22)$
  - Medium: Triangular $(8, 26, 45)$
  - High: Triangular $(30, 100, 100)$
- **Lane Density ($[0, 100]$ %):**
  - Low: Triangular $(0, 0, 40)$
  - Medium: Triangular $(20, 50, 80)$
  - High: Triangular $(60, 100, 100)$
- **Maximum Wait Time ($[0, 300]$ s):**
  - Short: Triangular $(0, 0, 90)$
  - Moderate: Triangular $(45, 120, 195)$
  - Long: Triangular $(150, 300, 300)$
- **Urgency Consequent ($[0, 100]$):**
  - Very Low $(0, 0, 25)$, Low $(10, 25, 45)$, Medium $(35, 50, 65)$, High $(55, 75, 90)$, Very High $(75, 100, 100)$
- **Green Duration Consequent ($[10, 60]$ s):**
  - Very Short $(10, 10, 20)$, Short $(15, 25, 35)$, Medium $(25, 35, 45)$, Long $(35, 45, 55)$, Very Long $(45, 60, 60)$

---

## 4. Baseline and Comparative Evaluation

### 4.1 Fixed-Time Baseline Definition
The baseline replicates standard electromechanical / fixed-time signal controllers:
- Alternates fixed green phases between NS and EW cyclically.
- Enforces an unvarying fixed 30.0-second green interval.
- Implements basic emergency preemption when an emergency vehicle is detected.

### 4.2 Comparative Results on 1,500 Test Scenarios

| Performance Metric | Fixed-Time Baseline | Mamdani Fuzzy System | Absolute Difference ($\Delta$) | Relative Improvement |
|---|---|---|---|---|
| **Phase Accuracy** | 57.33% (860/1500) | **88.27%** (1324/1500) | **+30.94 pp** | **+53.97%** |
| **Macro F1-Score** | 0.5732 | **0.8824** | **+30.92 pp** | **+53.96%** |
| **Emergency Compliance** | 100.0% (71/71) | **100.0%** (71/71) | 0.00 pp | Tied (100% compliant) |
| **Green Bounds Compliance** | 100.0% | **100.0%** | 0.00 pp | Tied ($10 \le t \le 60$) |
| **Mean Green Duration** | 30.00 s (fixed) | **33.26 $\pm$ 12.00 s** | +3.26 s | Dynamically adapted |
| **Green Duration Range** | $[30.0, 30.0]$ s | **$[15.33, 54.67]$ s** | Adaptive range | Full span coverage |

### 4.3 Per-Scenario Subgroup Accuracy

| Scenario Subgroup | Evaluation Count | Fixed Baseline Accuracy | Fuzzy Controller Accuracy | Gain ($\Delta$) |
|---|---|---|---|---|
| **Normal** | 739 scenarios | 52.10% | **93.23%** | **+41.13 pp** |
| **Difficult** | 227 scenarios | 50.22% | **58.15%** | **+7.93 pp** |
| **Boundary** | 237 scenarios | 75.95% | **91.56%** | **+15.61 pp** |
| **Stress** | 226 scenarios | 48.89% | **94.69%** | **+45.80 pp** |
| **Emergency** | 71 scenarios | 100.00% | **100.00%** | 0.00 pp (tied) |

### 4.4 Mandatory 20-Sample Benchmark (`data/sample_input.csv`)
On the standardized 20-scenario benchmark cases (TRF-001 to TRF-020):
- Fixed-Time Baseline Accuracy: **12 / 20 (60.0%)**
- Mamdani Fuzzy Controller Accuracy: **20 / 20 (100.0%)**

---

## 5. Product V1 Application and Implementation

### 5.1 Architecture and Tech Stack
- **Framework:** Streamlit 1.67.0
- **Service Layer:** `src/product_v1_service.py` decoupling UI from inference engine.
- **Model Storage:** Serialized Mamdani FIS bundle in `models/fuzzy_traffic_controller.pkl` with full metadata in `models/fuzzy_controller_metadata.json`.

### 5.2 Three User-Facing Tabs
1. **Signal Plan (Single Intersection State):**
   - Quick-load preset scenarios (Balanced, Congested NS, Emergency EW, Boundary limits).
   - Real-time input validation with contextual tooltips and error alerts.
   - Comprehensive results card: Phase badge, countdown dial, urgency meters, rule explanation, and CSV download.
2. **Batch CSV Validation & Inference:**
   - Upload custom CSV or select repository datasets (`data/sample_input.csv`).
   - Row-by-row validation report highlighting any format anomalies.
   - Batch inference results table with exportable predictions.
3. **Junction Time-Series Simulation:**
   - 60-second interactive multi-cycle simulation showing queue dissipation and adaptive phase transitions.

---

## 6. Verification, Testing, and Quality Assurance

### 6.1 Test Suite Summary
Testing followed the rigorous Step 6 and Step 7 protocols:

| Test ID | Category | Test Condition | Expected Behavior | Actual Behavior | Status |
|---|---|---|---|---|---|
| **T01** | Normal | `SCN-00773` valid state | Predict phase & green $\in [10, 60]$ | `phase=NS`, `green=26.93 s` | **PASS** |
| **T02** | Boundary | Lower limits (0 queue, 0% dens, 0 s wait) | Valid decision within bounds | `phase=EW`, `green=43.03 s` | **PASS** |
| **T03** | Boundary | Upper limits (100 queue, 100%, 300 s) | Valid decision within bounds | `phase=NS`, `green=54.67 s` | **PASS** |
| **T04** | Invalid | Out-of-range value (e.g. density=140%) | Reject with field error; withhold pred | Error displayed; no crash | **PASS** |
| **T05** | Invalid | Non-numeric string (e.g. queue="abc") | Reject with numeric type error | Error displayed; no crash | **PASS** |
| **T06** | Invalid | Missing required field | Reject with missing field alert | Error displayed; no crash | **PASS** |
| **T07** | Fault Injection | Missing model `.pkl` file | Display graceful setup error message | Clean `model_error`; instructions | **PASS** |
| **T08** | Recovery | Restored model `.pkl` file | Automatically recover and predict | Prediction resumes immediately | **PASS** |
| **T09** | Parity Check | UI Service vs direct Step 3 FIS | 0 field mismatches on identical input | 0 mismatches across all outputs | **PASS** |
| **T10** | Multi-Case Parity | 20-case browser DL CSV (`TRF-001`–`TRF-020`) | 20/20 match & exact SHA-256 | 20/20 PASS (`compare_step6_multicase.py`) | **PASS** |
| **T11** | Automated Suite | 19 unit tests in `src/test_step6_validation.py` | All 19 pass (incl. malformed-file checks) | 19/19 tests pass in 4.467 s | **PASS** |

---

## 7. Known Limitations and Future Work

### 7.1 Limitations
1. **Synthetic Data Universe:** All scenarios were synthetically modeled; real-world camera or inductive loop sensor noise is not incorporated.
2. **Isolated Single Intersection:** The current model addresses a two-phase isolated intersection and does not coordinate arterial green waves across multiple junctions.
3. **Difficult Scenario Ambiguity:** When opposing directions have virtually identical queue and wait metrics, both directions have nearly identical urgency scores, leading to modest accuracy improvement (+7.9 pp).
4. **No Direct Hardware Coupling:** Prototype runs in software/simulation; physical signal controller hardware (NEMA/170/2070) integration was not implemented.

### 7.2 Future Roadmap
- Integration with microscopic traffic simulators such as Eclipse SUMO or Aimsun.
- Extension to 4-phase and 8-phase dual-ring barrier intersection controllers with dedicated pedestrian and protected left-turn phases.
- Adaptive Neuro-Fuzzy Inference System (ANFIS) for data-driven auto-tuning of membership function parameters.

---

## 8. Member Contributions and Academic Acknowledgments

### 8.1 Individual Member Contributions

| Team Member | Role | Key Contributions |
|---|---|---|
| **Aayush Jha** | Team Lead & Developer | Two-stage Mamdani FIS architecture design, membership function tuning, rule formulation (27 urgency + 27 green rules), Product V1 Streamlit application (`app/app.py`), service layer (`src/product_v1_service.py`), and 8-slide presentation deck. |
| **Harshvardhan Bhakuni** | Member 1 (Data Engineer) | 10,000 synthetic traffic scenario generation (`src/generate_scenarios.py`), 5 traffic regimes (normal, difficult, boundary, stress, emergency), and data schema validation rules (`src/validate_data.py`). |
| **Abhinav Mishra** | Member 2 (Benchmarking & Analysis) | Fixed-time alternating baseline controller (`src/baseline.py`), baseline vs fuzzy benchmark analysis (`src/compare_baseline.py`), metric computation (+30.94 pp accuracy gain), and visualization figures (`results/step4/`). |
| **Prem Shankar** | Member 3 (QA & Testing) | Comprehensive 19-test automated verification suite (`src/test_step6_validation.py`, incl. malformed-file checks), prediction parity checker (`src/compare_step6_predictions.py`), and 20-case browser download comparison & checksum verification (`src/compare_step6_multicase.py`, `src/test_browser_download_comparison.py`). |

### 8.2 Acknowledgments
We express sincere gratitude to **Asst. Prof. Bipul Shahi** for faculty mentorship and continuous technical guidance throughout the Soft Computing Capstone Project. We also acknowledge **Galgotias University** and the School of Computing Science and Engineering for providing the academic infrastructure and computing curriculum.

---

## 9. Quick-Start and Reproduction Instructions

```powershell
# 1. Clone repository and checkout final documentation branch
git clone https://github.com/Aayush-07-ops/SC04-Adaptive-Traffic-Signal-Optimization-System-Controllers.git
cd SC04-Adaptive-Traffic-Signal-Optimization-System-Controllers
git checkout step-7-final-report

# 2. Install dependencies
pip install -r requirements-step7-runtime.txt

# 3. Verify dependency health
python -m pip check

# 4. Run automated test suite and CSV parity check
python -m unittest -v src/test_step6_validation.py
python src/compare_step6_predictions.py

# 5. Launch Product V1 Interactive Interface
python -m streamlit run app/app.py
```
Local application endpoint: `http://localhost:8501`
