# SC04 - Adaptive Traffic Signal Optimization System

> Soft Computing Capstone | Team: **Controllers** | Course/Section: **B.Tech CSE (AI), Section 32**  
> Faculty Guide: **Asst. Prof. Bipul Shahi** | Institution: **Galgotias University**

## Team members & roles
- **Aayush Jha (Team Lead)**: Repository architecture, Mamdani FIS modeling & evaluation, Streamlit Product V1 interface.
- **Harshvardhan Bhakuni (Member 1)**: Synthetic traffic data generation (10,000 scenarios), 5 scenario regimes, data validation rules.
- **Abhinav Mishra (Member 2)**: Fixed-time baseline benchmark implementation, comparative evaluation metrics, charts & visual analysis.
- **Prem Shankar (Member 3)**: Automated test suite (16 tests), CSV prediction parity check, browser download comparison & checksum audit.

## One-sentence problem
Given queues, density, waiting time, and emergency direction, choose the next phase and green duration.

## What this project is
A small traffic-junction simulator for **one simple two-phase junction** (North-South = NS, East-West = EW).
The app will choose which direction gets green and for how long, using queue and waiting-time information.

- **User:** a traffic operator studying one simple two-phase junction.
- **Baseline (Step 1):** a fixed-time signal (30 s NS, 30 s EW, alternating).
- **M1 method:** a fuzzy controller compared with the fixed-time signal.
- **M2 method:** Genetic Algorithm (GA) tuning of the controller, emergency and heavy-queue testing, deployed simulator.

Every member can explain the complete Step 1 implementation and baseline rules.

## Project path (eight steps)
| Step | Stage | What happens | Status |
|---|---|---|---|
| 1 | M1 | Define one simple two-phase junction | **In progress** |
| 2 | M1 | Generate and validate traffic states (10,000+) | Not started |
| 3 | M1 | Build the fixed-time signal and queue updates | Not started |
| 4 | M1 | Build fuzzy phase priority and green duration | Not started |
| 5 | M1 | Create the working junction Product V1 | Not started |
| 6 | M2 | Use GA to tune controller parameters | Not started |
| 7 | M2 | Compare controllers in difficult traffic cases | Not started |
| 8 | M2 | Deploy Product V2 and finish all evidence | Not started |

## Repository layout
```
README.md                  <- you are here
requirements.txt           <- Python packages
docs/STEP-1.md             <- Step 1 project contract
docs/baseline-pseudocode.md
docs/test-cases.md         <- five mandatory cases + one invalid case
docs/product-v1-sketch.png <- Product V1 screen sketch
docs/git-workflow.md       <- commit plan and Git help
docs/faculty-demo-script.md
data/README.md             <- field meanings, units, sources, assumptions
data/sample_input.csv      <- 20 valid starter rows
data/invalid_input.csv     <- deliberately wrong row (kept separate)
src/validate_data.py       <- data validator
src/baseline.py            <- tiny runnable fixed-time baseline
notebooks/  app/  report/  <- used in later steps
results/step1/             <- validation logs, baseline output, screenshots
```

## How to run (from a fresh clone)
```bash
git clone https://github.com/Aayush-07-ops/SC04-Adaptive-Traffic-Signal-Optimization-System-Controllers.git
cd SC04-Adaptive-Traffic-Signal-Optimization-System-Controllers
python -m venv .venv
# Windows PowerShell:  .\.venv\Scripts\Activate.ps1
# macOS/Linux:         source .venv/bin/activate
pip install -r requirements.txt

# Run data validation on valid starter sample (expect: PASS)
python src/validate_data.py
# Actual recorded log: results/step1/validation_pass.txt

# Run data validation on invalid test sample (expect: EXPECTED FAIL)
python src/validate_data.py --file data/invalid_input.csv --expect-fail
# Actual recorded log: results/step1/validation_expected_fail.txt

# Run baseline fixed-time controller
python src/baseline.py
# Actual recorded log: results/step1/baseline_run.txt
```

## Honest data statement
All Step 1 rows are **hand-written teaching/test values, not real measured traffic data.**
The 10,000+ records required later will come from a reproducible simulator (Step 2) and will be labelled as simulated.

## Step 1 checklist
See `docs/STEP-1.md` -> "Step 1 completion evidence".

## Step 2 - Generated scenarios
- File: data/generated/traffic_scenarios_10000.csv (10,000 valid rows, seed 42)
- All rows are GENERATED scenarios, not real field observations.
- Extra column: scenario_type (normal, boundary, stress, difficult, emergency)
- Mix: normal 5000, boundary 1500, stress 1500, difficult 1500, emergency 500
- Assumptions (temporary): max queue 60 vehicles, max wait 300 s,
  density rises with queue length plus noise, wait rises with queue length plus offset
- Invalid test rows: data/generated/invalid_test_scenarios.csv (120 rows, each breaks one rule)
- Generator: src/generate_scenarios.py | Validator: src/validate_data.py
- Report: data/reports/scenario_quality_report.md
