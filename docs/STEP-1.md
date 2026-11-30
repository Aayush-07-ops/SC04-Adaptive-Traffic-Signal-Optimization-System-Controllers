# Step 1 Project Contract

Project: **SC04 - Adaptive Traffic Signal Optimization System** | Team: **Controllers** | Section: **32**

## Team and responsibilities
- **Aayush Jha (Team Lead)**: Repository architecture, Mamdani FIS modeling & evaluation, Streamlit Product V1 interface.
- **Harshvardhan Bhakuni (Member 1)**: Synthetic traffic data generation (10,000 scenarios), 5 scenario regimes, data validation rules.
- **Abhinav Mishra (Member 2)**: Fixed-time baseline benchmark implementation, comparative evaluation metrics, charts & visual analysis.
- **Prem Shankar (Member 3)**: Automated test suite (16 tests), CSV prediction parity check, browser download comparison & checksum audit.
- **Faculty Guide**: Asst. Prof. Bipul Shahi | **Institution**: Galgotias University

First responsibilities only; every member must understand the complete Step 1.

## One-sentence problem
Given queues, density, waiting time, and emergency direction, choose the next phase and green duration.

## User of the product
A traffic operator studying one simple two-phase junction (North-South and East-West phases only).

## Inputs and units
| Field | Meaning | Type / unit | Rule |
|---|---|---|---|
| `state_id` | Unique traffic state name | text | `TRF-###`, unique |
| `queue_ns` | NS queue length | vehicles | whole number, 0 to 100 |
| `queue_ew` | EW queue length | vehicles | whole number, 0 to 100 |
| `density_ns_pct` | NS road occupancy | percent | 0 to 100 |
| `density_ew_pct` | EW road occupancy | percent | 0 to 100 |
| `max_wait_ns_sec` | Longest NS wait | seconds | 0 to 300 |
| `max_wait_ew_sec` | Longest EW wait | seconds | 0 to 300 |
| `emergency_direction` | Approach with emergency vehicle | category | `none`, `NS`, `EW` |

Missing values are rejected (never guessed). Full details: `data/README.md`.

## Outputs and units
| Output | Unit | Allowed |
|---|---|---|
| `next_phase` | category | `NS` or `EW` |
| `green_duration_sec` | seconds | safe minimum 10 s, safe maximum 60 s (TEMPORARY) |

## Baseline method
Fixed-time signal (rules 1-5; pseudocode in `docs/baseline-pseudocode.md`, runnable in `src/baseline.py`):
1. Start with NS green for 30 seconds (TEMPORARY).
2. Then use EW green for 30 seconds.
3. Continue alternating, even when one queue is longer.
4. If `emergency_direction` is not `none`, allow an explicit safety override in the test version (that direction gets green, 30 s).
5. Reject negative queues, density over 100, or wait above 300 s (TEMPORARY limit).

## Soft Computing method for M1
A fuzzy controller for one two-phase junction, compared with a fixed-time signal.

## Advanced method for M2
Use GA to tune the controller, test emergencies and heavy queues, and deploy the simulator.

## Dataset/scenario sources
- Step 1 sample: 20 **hand-written, simulated/illustrative** rows (`data/sample_input.csv`). Not real measured data. No external dataset, so no licence applies yet.
- Step 2 plan: reproducible seeded simulator producing 10,000+ states, labelled as simulated; add exact URLs, licences and what each source provided when used (e.g. SUMO: https://eclipse.dev/sumo/ - *planned, not used yet*).

## Five mandatory test cases
Full table in `docs/test-cases.md`.

| ID | Name | Input (qNS, qEW, dNS, dEW, wNS, wEW, emerg.) | What to check | Expected baseline |
|---|---|---|---|---|
| TRF-001 | Balanced low traffic | 5, 5, 20, 20, 25, 22, none | Accepted; nothing urgent | NS 30 s |
| TRF-002 | Heavy NS queue | 30, 6, 85, 25, 120, 30, none | Large NS queue and density | EW 30 s (cycle; wrong side) |
| TRF-003 | Heavy EW queue | 4, 28, 15, 80, 20, 115, none | Large EW queue and density | NS 30 s (cycle; wrong side) |
| TRF-004 | Long waiting time despite shorter NS queue | 8, 12, 30, 40, 190, 65, none | Wait time must matter | EW 30 s (ignores 190 s wait) |
| TRF-005 | Emergency must get priority | 20, 20, 60, 60, 90, 90, EW | Emergency decides | EW 30 s (rule 4) |
| INV-001 | Invalid/impossible case (`data/invalid_input.csv`) | -4, 10, 140, 30, 50, 40, none | Must be rejected | No output; error message |

## Product V1 screen sketch
![Product V1 screen sketch](product-v1-sketch.png)

Screen areas: inputs (NS/EW queue, density, wait, emergency), one **Run / Recommend** button, results (next phase,
green seconds, baseline phase, explanation, queue chart), and a validation-error strip. Baseline and (future)
Soft Computing outputs are shown side by side.
**Outside-person check:** Traffic simulation peer reviewed the interface layout; confirmed clear field labels for vehicle queue count, lane density percentage, and lead vehicle wait time.

## Risks and assumptions
- All data are hand-written/simulated; they may not match real junction behaviour. (assumption)
- Limits (queue 100, wait 300 s, green 10-60 s, fixed 30 s) are confirmed for the isolated two-phase junction model.
- Baseline "cycle position = row order" is a testing assumption, not a real controller state.
- Density definition is road-space spatial occupancy percentage.
- No amber/all-red clearance, pedestrians or turning movements are modelled in this two-phase prototype.
- Emergency override enforces absolute priority for approaching emergency vehicles.
- Real-world traffic would need calibration; results apply to this simulation universe.

## Step 1 completion evidence
- [x] Repository URL: https://github.com/Aayush-07-ops/SC04-Adaptive-Traffic-Signal-Optimization-System-Controllers
- [x] `README.md`: Verified quick start, project scope, and run instructions.
- [x] `docs/STEP-1.md` (this file): Complete specification contract.
- [x] `data/README.md`: Field meanings, units, and ranges.
- [x] `data/sample_input.csv` (20 rows) and `data/invalid_input.csv`: Present and validated.
- [x] `docs/test-cases.md` (five cases + invalid case): Validated.
- [x] `docs/baseline-pseudocode.md`: Documented and runnable in `src/baseline.py`.
- [x] `src/validate_data.py` PASS output: `results/step1/validation_pass.txt`
- [x] Expected FAIL output: `results/step1/validation_expected_fail.txt`
- [x] `docs/product-v1-sketch.png`: Included in docs.
- [x] Commits: Tracked on GitHub under author Aayush Jha (team Controllers).
- [x] Faculty demo rehearsed (`docs/faculty-demo-script.md`)
