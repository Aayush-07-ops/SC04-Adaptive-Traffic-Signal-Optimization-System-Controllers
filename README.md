# SC04 — Adaptive Traffic Signal Optimization System
> **Soft Computing Capstone Project (2026)**  
> **Team Name:** Controllers  
> **Course & Section:** B.Tech CSE (AI), Section 32  
> **Team Members:** Aayush Jha (Lead), Harshvardhan Bhakuni, Abhinav Mishra, Prem Shankar  
> **Faculty Guide:** Asst. Prof. Bipul Shahi  
> **Institution:** Galgotias University — School of Computing Science and Engineering  
> **Active Milestone Branches:** `step-7-final-report` / `step-8-final-demo`

---

## 1. Project Overview

Fixed-time traffic signals operate on predetermined timing cycles (e.g., 30 seconds green per phase), resulting in extensive vehicle delays on saturated approaches while empty lanes waste allocated green time.

This project implements **SC04: Adaptive Traffic Signal Optimization System**, a two-phase (North-South / East-West) signal controller based on a **two-stage Mamdani Fuzzy Inference System (FIS)**:
1. **Direction Urgency Computation:** 27 Mamdani fuzzy rules evaluate queue length, lane density, and driver wait time to compute directional urgency scores $[0, 100]$.
2. **Emergency Preemption Override:** Simulated immediate green phase priority for emergency vehicles (100% compliance in simulation).
3. **Adaptive Green Duration Allocation:** 27 Mamdani fuzzy rules map competing traffic pressures to continuous green phase durations $[10, 60]$ seconds.

### Key Results
- **Phase Accuracy:** **88.27%** vs **57.33%** fixed-time baseline (**+30.94 pp** improvement).
- **Macro F1-Score:** **0.8824** vs **0.5732** (**+30.92 pp**).
- **Emergency Compliance:** **100.0%** across all scenarios.
- **Green Duration Safety Bounds:** **100.0%** within $[10, 60]$ s.
- **Adaptive Range:** 15.33 s (light traffic) to 54.67 s (congested traffic) with mean $33.26 \pm 12.00$ s.
- **Product V1 Application:** 17/17 automated verification checks pass; 19/19 automated unit tests pass in 4.467 s (including malformed-file checks and 20-case browser-download parity).

---

## 2. Quick Start on Windows

Open the project root in VS Code or PowerShell. Use **Python 3.12+ (tested on Python 3.14.3)** and the recorded model-compatible environment.

```powershell
# 1. Clone repository
git clone https://github.com/Aayush-07-ops/SC04-Adaptive-Traffic-Signal-Optimization-System-Controllers.git
cd SC04-Adaptive-Traffic-Signal-Optimization-System-Controllers

# 2. Checkout the final documentation branch
git checkout step-7-final-report

# 3. Create and activate a virtual environment (optional but recommended)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 4. Install recorded runtime dependencies
python -m pip install -r requirements-step7-runtime.txt

# 5. Verify dependency integrity
python -m pip check

# 6. Run automated test suite and parity check
python -m unittest -v src/test_step6_validation.py
python src/compare_step6_predictions.py

# 7. Launch Product V1 Streamlit Interface
python -m streamlit run app/app.py
```

### First User Action and Expected Result
1. Open the browser at `http://localhost:8501`.
2. On **Tab 1 ("Signal Plan")**, click the preset button **"Balanced Busy"**.
3. The inputs are auto-populated (`queue_ns=45`, `queue_ew=40`, `density_ns_pct=60`, `density_ew_pct=55`, `max_wait_ns_sec=120`, `max_wait_ew_sec=110`, `emergency_direction=none`).
4. Click **"Compute Fuzzy Signal Decision"**.
5. The application renders:
   - Green phase winner badge: **Phase NS**
   - Allocated green duration: **~35 to 40 seconds**
   - Directional urgency meters: **NS Urgency > EW Urgency**
   - Educational use notice and downloadable CSV prediction button.

---

## 3. Repository Structure & Milestone Evidence

```
SC04-Adaptive-Traffic-Signal-Optimization-System-Controllers/
├── app/
│   └── app.py                             # Product V1 Streamlit 3-tab user interface
├── src/
│   ├── baseline.py                        # Fixed-time alternating baseline
│   ├── generate_scenarios.py              # 10,000 synthetic scenario generator
│   ├── validate_data.py                   # Data validator rules
│   ├── step3_fuzzy_controller.py          # Mamdani FIS design and evaluation
│   ├── compare_baseline.py                # Baseline vs fuzzy benchmark
│   ├── product_v1_service.py              # Service layer, input validation, inference
│   ├── test_step5_product_v1.py           # 17 Step 5 automated verification checks
│   ├── test_step6_validation.py           # 9 Step 6 unittest test cases
│   └── compare_step6_predictions.py       # CSV prediction parity checker
├── models/
│   ├── fuzzy_traffic_controller.pkl       # Serialized Mamdani FIS model
│   └── fuzzy_controller_metadata.json     # Model metrics and training metadata
├── docs/
│   ├── STEP-1.md ... STEP-6.md            # Milestone records 1 through 6
│   ├── STEP-7.md                          # Step 7 milestone record and report
│   ├── SC04_Presentation.pptx             # 8-slide presentation deck (PowerPoint)
│   └── SC04_Presentation.pdf              # 8-slide presentation reading copy (PDF)
├── report/
│   └── final_report.md                    # Comprehensive final project report
├── presentation/
│   ├── project_presentation.pptx          # Step 7 & 8 presentation deck
│   └── project_presentation.pdf           # Step 7 & 8 presentation PDF
├── results/
│   ├── step4/                             # Baseline comparison charts & CSVs
│   └── step5/                             # Product V1 screenshots & test evidence
├── data/
│   ├── sample_input.csv                   # 20-sample test benchmark (TRF-001–020)
│   ├── processed/                         # Train (7k), Validation (1.5k), Test (1.5k)
│   └── reports/                           # Parity & fresh check logs
├── requirements-step7-runtime.txt         # Tested runtime dependencies
└── requirements.txt                       # Full environment specification
```

---

## 4. Milestone Verification Status

| Step | Milestone Name | Key Evidence Path | Outcome / Metric |
|---|---|---|---|
| **Step 1** | Baseline | `src/baseline.py`, `docs/STEP-1.md` | Fixed-time controller (30 s alternating) |
| **Step 2** | Data Pipeline | `data/sample_input.csv`, `src/validate_data.py` | 10,000 scenarios generated & validated |
| **Step 3** | Fuzzy Controller | `models/fuzzy_traffic_controller.pkl` | Mamdani FIS: 88.27% phase accuracy |
| **Step 4** | Baseline Comparison | `results/step4/step4_comparison_bar.png` | Baseline (57.33%) vs Fuzzy (88.27%): **+30.94 pp** |
| **Step 5** | Product V1 UI | `app/app.py`, `results/step5/step5_ui_*.png` | Streamlit app, 17/17 checks PASS |
| **Step 6** | Testing & Validation | `docs/STEP-6.md`, `src/test_step6_validation.py` | 19/19 unittest tests PASS in 4.467 s |
| **Step 7** | Final Documentation | `docs/STEP-7.md`, `presentation/`, `report/` | 8-slide PPTX/PDF, fresh-check PASS |
| **Step 8** | Demonstration & Showcase| `docs/STEP-8.md`, LinkedIn showcase post | Final handover & public demonstration |

---

## 5. Honest Academic Statement
All 10,000 traffic scenarios evaluated in this project are **synthetically generated** for academic demonstration and controller validation. No physical sensor or field traffic recordings were utilized. This prototype is an academic decision-support tool and is not certified for real-world municipal signal deployment without prior hardware-in-the-loop validation and field safety fail-safes.
