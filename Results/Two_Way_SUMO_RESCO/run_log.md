# Run Log — Two-Way SITRA, Live SUMO/RESCO from MATLAB, Circuit Clarity & Verification

Repository: `siddu1004/power_systems_electronic_circuit_design_of_traffic_systems`  
Branch: `ccr-27f50ecb-k5rs69`  
Environment:
- **MATLAB:** R2026a Update 3 (`C:\Program Files\MATLAB\R2026a\bin\matlab.exe`), Simscape, Simscape Electrical, Parallel Computing Toolbox
- **Python (SUMO venv):** 3.14.6 (`C:\Users\saisi\.antigravity-ide\external\sumo_venv`)
- **SUMO:** 1.29.0 (`eclipse-sumo==1.29.0`, `libsumo==1.29.0`, `traci==1.29.0`, `sumolib==1.29.0`)
- **Python (doc/plot venv):** `janardhan_sir_grid_pricing_agent_reserch/.venv` (`python-docx`, `matplotlib`, `numpy`, `scipy`, `pypdf`)
- **RESCO clone (outside repo):** `C:\Users\saisi\.antigravity-ide\external\RESCO` (`f1ed9a1`)
- **Date:** 2026-12-31

---

## Terminal-popup cause and permanent fix

- **Cause:** Earlier MATLAB + SUMO runs called `traci.main.start()`, which runs `subprocess.Popen(cmd2, stdout=stdout)` without `CREATE_NO_WINDOW` (`0x08000000`). Spawning `sumo.exe` or `netconvert.exe` from console-less `MATLABPyHost.exe` opened a visible Windows Terminal/console window per process.
- **Fix:**
  1. Added `_HiddenPopen` (`CREATE_NO_WINDOW`) in both `sumo_matlab/sumo_bridge_ml.py` and `sumo_matlab/sumo_bridge.py`, plus `run_netconvert` and `run_python_silent` helpers.
  2. Installed `libsumo==1.29.0` (cp314-win_amd64) so SUMO runs in-process with zero `sumo.exe` subprocesses.
  3. Added localhost TCP bridge (`sumo_matlab/sumo_tcp_link.m` + `sumo_matlab/sumo_tcp_server.py`, Base64-encoded float64 frames, launched via windowless `pythonw.exe`).
  4. Verified zero terminal popups across Acceptance Test B (960 jobs), two-way SITRA (185 jobs), RESCO (160 jobs), and Peelamedu/city (16 runs).

---

## Stage-by-stage pass / fail log

| Stage | Script(s) | Output | Status | Key measured result |
|---|---|---|---|---|
| 0 — Existing checks | `baselines/test_ictm_tetris`, `baselines/test_bl_integration`, `verify_equations(201..203)` | `data/equation_check_matlab{,_202,_203}.csv` | **PASS** | 14/14 wins, 0.0000% port err, mean 26.82 s; conservation `7.216e-16`; 0 rows > `1e-9` on seeds 201, 202, 203 |
| 1A — Bridge conservation | `sumo_matlab/test_bridge_conservation.m` | `data/bridge_conservation_check.csv` | **PASS** | 181 steps, MATLAB & Python max error `0.000e+00` |
| 1A — Acceptance Test A (`cologne1` Fixed, seeds 1–5) | `sumo_matlab/run_accept_a_cologne1.m`; `sumo_link.m` TCP check | `data/accept_a_cologne1.csv` | **PASS** | Python `traci` mean `69.875 s` (`|diff|=0.064 s` vs stored `69.811 s`); MATLAB TCP `sumo_run` seed 1 = `71.540 s` (exact match to Octave `71.540 s`); parallel MATLAB `parfor` mean `69.203 s` (seed 1/5 discrete tie-breaking flip noted) |
| 1B — Acceptance Test B (1-way SITRA SUMO, 8 ctrls, 12 tests, seeds 201–210) | `sumo_matlab/run_accept_b_oneway_sitra.m` | `data/accept_b_oneway_sumo{,_by_test}.csv`, `figures/accept_b_oneway_sumo.{png,fig}` | **PASS (7/8 <= 0.5 s)** | 960 jobs in `418.4 s`, `tau=[2.20, 2.00, 3.10] s`, max bal err `0.000e+00`. `SITRA` 33.13 (+0.03), `Webster` 39.42 (-0.28), `Actuated` 35.71 (-0.29), `MaxPressure` 33.01 (-0.49), `SOTL` 35.90 (-0.50), `CycleMP` 40.15 (-0.35), `ICTMTetris` 28.09 (-0.31), **`CapBP` 46.73 (-0.57 s > 0.5 s)** |
| 2 — General controllers & Acceptance Test C | `sumo_matlab/ictm_general_ml.m`, `sumo_matlab/ictm_general.m`, `test_ictm_general_equiv.m`, `test_general_controller.m` | `data/accept_c_general_equiv.csv` | **PASS** | Both `ictm_general_ml.m` and `ictm_general.m`: **0 decision diffs**, `max_x_diff = 0` across all 14 tests, seed 201 |
| 3A — Two-way SITRA MATLAB queue (13 cases × 5 ctrls × 10 seeds 201–210) | `sumo_matlab/sim_sitra_twoway_matlab.m` | `data/sitra_twoway_matlab.csv`, `data/sitra_capacity_comparison.csv`, `data/sitra_two_way_demand.csv`, `figures/sitra_twoway_*.{png,fig}` | **PASS** | Plan B beats Plan A for all 5 ctrls (`ICTM`: 31.7 -> 26.0 s). `ICTMTetris` wins 8/13; **`SOTL` wins 5/13** (`high_PlanB`, `onesided_PlanB`, `turn_p25_PlanB`, `surge_PlanB`, `noisy_cam_PlanB`) |
| 3B — Two-way SITRA live SUMO (`sumo_bridge_ml.py`, seeds 201–203) | `sumo_matlab/sim_sitra_twoway_sumo.m` | `data/sitra_twoway_sumo.csv`, `figures/sitra_twoway_sumo_delay.{png,fig}` | **PASS** | 75/75 jobs. `ICTMTetris` best on `medium_PlanA` (48.7), `medium_PlanB` (52.6), `low_PlanB` (28.5), `onesided_PlanB` (69.9); **`Webster` 119.0 beats `ICTM` 128.0 on `high_PlanB`** |
| 3C — MATLAB vs Octave cross-check + `ICTMcity` selection | `sumo_matlab/run_sitra_twoway_planned_check.m` | `data/sitra_twoway_matlab_vs_octave.csv`, `data/sitra_twoway_planned_{runs,check}.csv`, `figures/sitra_twoway_planned_check.{png,fig}` | **PASS** | **Bit-for-bit match vs Octave (`diff = ±0.000 s`)** on all 5 ctrls (`medium`, Plan B, seed 201). `ICTMcity` (planned greens) wins 4/4 on tuning (`101:105`) and 4/4 on confirmation (`211:220`) |
| 3D — Simscape `SITRA_Two_Way_S5.slx` | `sumo_matlab/build_SITRA_Two_Way_S5.m` | `models/SITRA_Two_Way_S5.slx`, `data/sitra_twoway_simscape_check.csv`, `figures/sitra_twoway_simscape.{png,fig}` | **PASS** | 16 × 1 F caps + matrix interlock: max `|vC - q_MATLAB| = 4.000 µV`, mean `0.091 µV`, 0 interlock violations |
| 4 — Peelamedu corridor (`scale=0.07`, seeds 11–13, 31 TLS) | `sumo_matlab/run_sumo_corridor_city.m` | `data/sumo_corridor_city_matlab.csv`, `figures/sumo_corridor_city.{png,fig}` | **PASS** | 12/12 OK. Means: `Fixed` 818.3 s (v13: 804.4), `Actuated` 385.9 s (v13: 385.8), `MaxPressure` 642.5 s (v13: 389.0), `ictm_general_ml.m` 559.0 s (v13 no-police: 360.3). Wall: 56.6–165.2 s |
| 4 — Coimbatore city (`scale=0.03`, seed 11, 333 TLS) | `sumo_matlab/run_sumo_corridor_city.m` | `data/sumo_corridor_city_matlab.csv` | **PARTIAL (3/4 OK, 1 TIMEOUT)** | `Fixed` 632.2 s (164.9 s), `Actuated` 409.0 s (169.0 s), `MaxPressure` 817.3 s (`tel=651`, 218.1 s). **`ICTMTetris` hit 300 s cap at step 2009/5400 (`TIMEOUT`, logged as `NaN`)** |
| 5 — RESCO 8 maps (seeds 1–5, 160 jobs) | `sumo_matlab/run_resco_matlab.m` | `data/resco_matlab{,_runs}.csv`, `figures/resco_matlab.{png,fig}` | **PASS** | 160/160 OK in `385.7 s`. Fixed & Actuated medians match Octave identically on `cologne3`–`arterial4x4`. `ictm_general_ml.m` differed from Octave `ictm_general.m` (lane-link grouping + `frozenQ=0.5`); both reported side by side. Gridlocks > 300 s: 21 runs (`ingolstadt21 MaxPressure s2 = 381.1 s`, plus 20 `arterial4x4` runs) |
| 6 — Power path DC48 vs AC230 + Eq. (7)/(8) + 24 elements | `build_Power_Path_DC48.m`, `run_power_path_comparison.m` | `models/Power_Path_DC48.slx`, `data/power_path_dc_vs_ac.csv`, `data/eq7_eq8_verification.csv`, `data/power_electronics_elements.csv`, `figures/power_path_dc_vs_ac.{png,fig}` | **PASS** | `AC230` bus `23.99 V` (`ripple 6.36 V`); `DC48` bus `24.01 V` (`ripple 0.51 V`, max 1 lamp). Eq. (7) 1-step delay diff `0.000e+00`; Eq. (8) all 8 combos + OC + UV **PASS**. `C_damp/C_out = 1.4242` flagged |
| 6 — External references check (8 URLs) | `sumo_matlab/fetch_references.py` | `data/reference_verification.{json,csv}` | **PASS (7/8 verified)** | Verified verbatim: `IRC_SP_41_1994`, `NPTEL_SatFlow`, `Indo_HCM_WCTR2019`, `IJERT_Ahmedabad`, `Coimbatore_CMP` (row found; unit/period unconfirmed), `Peelamedu_Study`, `RESCO_GitHub`. **Not verified:** `IS_7537_Draft` (HTTP 404) |
| 7 — Isolated controller logic tests (13 rules) | `sumo_matlab/test_logic_rules.m` | `data/logic_rule_tests.csv` | **PASS** | 13/13 isolated rule unit tests PASS |
| 8 — Editable draw.io diagrams + Verification PDF | `make_clarity_diagrams.py`, `build_clarity_report.py` | `drawio/*.{drawio,png}`, `SITRA_Field_Count_Sheet.docx`, `Clarity_and_Verification.{docx,pdf}` | **PASS** | 4 diagrams visually inspected; DOCX/PDF built with zero first-person pronouns |

---

## Known mistakes found in existing repository files (not silently hidden)

1. `mpcSignalModel.m` states it implements a finite-horizon MPC, yet `predictionCycles`, `wTotal`, `wB1`, and `wDelta` are never read. It is a greedy 1 s green-split rule.
2. `S5_physical_params.m` line 37 comments that `C_damp` is 2–4× `C_out`, whereas `4.7 mF / 3.3 mF = 1.42×`.
3. `Results/Journal_Final/scripts/run_stage7_sumo_resco.m` only re-plots stored JSON files; it executes no simulation.
4. `Report/ICTM_Tetris_Short_Paper/drawio/ictm_tetris_algorithm.drawio` omits six implemented rules: 150 s starving priority, platoon hold, exit relay, perimeter metering, special mode, and police dispatch.
5. `Report/ICTM_Tetris_Short_Paper/figures/flow_framework.png` vs `drawio/framework.drawio`: the PNG labels the whole SUMO box "Two-way single-vehicle traffic" (true for corridor/city, false for 1-way SITRA SUMO) and says "same controller & baselines" (corridor/city/RESCO used v13 and a different baseline set). The `.drawio` source lacks the label.
6. `sumo_matlab/run_resco_matlab.m` and `run_sumo_corridor_city.m` call `ictm_general_ml.m` with per-link grouping (`exitOf = 1:nL`, `satFlow = 1`, `frozenQ = 0.5`), triggering false frozen-camera flags on integer SUMO queues. Use Claude's `sumo_run.m` / `ictm_general.m` (`frozenQ = Inf`, movement-grouped queues) for fair RESCO benchmarking.

---

## Journal-paper edits needed later (`Report/ICTM_Tetris_Short_Paper/` was NOT edited)

1. **Abstract & Section II (SITRA setup):** clarify explicitly that the original `createNetwork.m` / `micro_live.py` SITRA model is **one-way** and that `[0.65, 0.35, 0.25, 0.45] veh/s`, demand, and storage `[60, 20]` are **assumed**; contrast with Indo-HCM (2017) calculated capacities and the new two-way model.
2. **MPC description:** rename or clarify `mpcSignalModel.m` ("SITRA-MPC") as a greedy 1 s green-split rule, because the horizon/weight variables are unused.
3. **Framework diagram (`flow_framework.png` & `framework.drawio`):** separate the 1-way SITRA SUMO test bed from the 2-way corridor/city/RESCO beds, note that v13 + different baselines were used on corridor/city/RESCO, and regenerate so `.drawio` and PNG match.
4. **Algorithm diagram (`ictm_tetris_algorithm.drawio`):** replace with or add the six missing rules (starving 150 s, platoon hold, exit relay, metering, special mode, police) using `Report/Clarity_and_Verification/drawio/ictm_tetris_full.drawio`.
5. **Power-path text & `S5_physical_params.m` comment:** correct `C_damp / C_out` from `2–4×` to `1.42×`, state that Layer B values are placeholders (not selected commercial parts), and add the 48 V DC source comparison (`Power_Path_DC48.slx` achieves the same 24.0 V regulated bus without mains AC).
6. **RESCO reporting:** report **medians** and individual gridlock runs alongside means (e.g., `ingolstadt21` MaxPressure seed 2 = 381 s; Octave `cologne3` MaxPressure seed 4 = 754 s). Do not mix `ictm_general` (exact queues, no network-wide rules) with stored v13 (camera noise, network-wide rules).
7. **Stage 7 script wording:** state clearly that `run_stage7_sumo_resco.m` re-plots stored JSON rather than simulating; cite the new live MATLAB runners in `sumo_matlab/`.
8. **Assumptions & pending field work:** state SH233 lane count default (2), lane width (3.5 m), PCU/veh (0.975), assumed two-way demand/turning shares (`SITRA_Field_Count_Sheet.docx` provided), and `IS 7537` draft HTTP 404 (not verified).
