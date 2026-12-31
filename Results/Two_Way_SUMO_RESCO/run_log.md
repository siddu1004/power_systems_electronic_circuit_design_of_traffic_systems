# Run Log — Unified `sumo_bridge.py` + `sumo_run.m` + `ictm_general.m` Verification

Repository: `siddu1004/power_systems_electronic_circuit_design_of_traffic_systems`  
Branch: `ccr-27f50ecb-k5rs69`  
Environment:
- **MATLAB:** R2026a Update 3, Simscape, Simscape Electrical, Parallel Computing Toolbox
- **Python (SUMO venv):** 3.14.6 (`C:\Users\saisi\.antigravity-ide\external\sumo_venv`)
- **SUMO:** 1.29.0 (`eclipse-sumo==1.29.0`, `libsumo==1.29.0`, `traci==1.29.0`, `sumolib==1.29.0`)
- **Transport:** `sumo_matlab/sumo_tcp_link.m` + `sumo_matlab/sumo_tcp_server.py` (windowless `pythonw.exe`, Base64 float64 frames, zero console popups)
- **Unified SUMO pipeline:** `sumo_matlab/sumo_bridge.py` + `sumo_matlab/sumo_run.m` + `sumo_matlab/ictm_general.m` (`frozenQ = Inf`) + `sumo_matlab/simple_controllers.m` (`Webster`, `Actuated`, `MaxPressure`, `SOTL`)
- **Archived superseded outputs:** `Results/Two_Way_SUMO_RESCO/invalid/` (`sumo_bridge_ml.py` / `ictm_general_ml.m`)
- **RESCO clone (outside repo):** `C:\Users\saisi\.antigravity-ide\external\RESCO` (`f1ed9a1`)
- **Date:** 2026-12-31

---

## Stage-by-stage pass / fail log

| Stage | Script(s) | Output | Status | Key measured result |
|---|---|---|---|---|
| 0 — Existing checks & Eq. (1)–(5), (9)–(16) | `baselines/test_ictm_tetris`, `baselines/test_bl_integration`, `verify_equations(201..203)` | `data/equation_check_matlab{,_202,_203}.csv` | **PASS** | 14/14 wins, 0.0000% port err, mean 26.82 s; conservation `7.216e-16`; 0 rows > `1e-9` on seeds 201–203 |
| 1A — Bridge conservation & Acceptance A | `test_bridge_conservation.m`, `run_accept_a_cologne1.m`, `sumo_run` | `data/bridge_conservation_check.csv`, `data/accept_a_cologne1.csv` | **PASS** | 181 steps, error `0.000e+00`; `cologne1` Fixed seed 1 via `sumo_run` = `71.540 s` (`bal=0`, `conf=0`, exact match to Octave) |
| 1B — Acceptance B (1-way SITRA SUMO, 960 jobs) | `sumo_matlab/run_accept_b_oneway_sitra.m` | `data/accept_b_oneway_sumo{,_by_test}.csv`, `figures/accept_b_oneway_sumo.{png,fig}` | **PASS (7/8 <= 0.5 s)** | `tau = [2.20, 2.00, 3.10] s`, max error `0.000e+00`. `SITRA` 33.13 (+0.03), `Webster` 39.42 (-0.28), `Actuated` 35.71 (-0.29), `MaxPressure` 33.01 (-0.49), `SOTL` 35.90 (-0.50), `CycleMP` 40.15 (-0.35), `ICTMTetris` 28.09 (-0.31), **`CapBP` 46.73 (-0.57 s)** |
| 2 — General controllers (`ictm_general.m`, `SOTL`) | `test_general_controller.m`, `test_ictm_general_equiv.m`, `simple_controllers.m` | `data/accept_c_general_equiv.csv` | **PASS** | `ictm_general.m` and `ictm_general_ml.m`: 0 diffs across T1–T14 (seed 201). `simple_controllers('SOTL', ...)`: **0 diffs** vs `baselines/bl_ctrl_sotl.m` across T1–T14 (seed 201) |
| 3A — Two-way SITRA MATLAB queue (13 cases × 6 ctrls, seeds 201–210) | `sumo_matlab/sim_sitra_twoway_matlab.m` | `data/sitra_twoway_matlab.csv`, `figures/sitra_twoway_plans_ab.{png,fig}`, `figures/sitra_twoway_matlab_delay.{png,fig}` | **PASS** | Plan B beats Plan A for all 6 ctrls. `ICTMcity` wins **9/13**, `ICTMTetris` wins **1/13** (`lamp_fault_PlanB`), **`SOTL` wins 3/13** (`high_PlanB` 57.5, `onesided_PlanB` 34.5, `surge_PlanB` 34.6 s) |
| 3B — Two-way SITRA live SUMO (6 cases × 2 plans × 10 seeds 211–220 × 6 ctrls = 720 runs) | `sumo_matlab/run_two_way_sitra_confirm.m` (`sumo_bridge.py` + `sumo_run.m`) | `data/sitra_twoway_sumo{,_runs}.csv`, `figures/sitra_twoway_sumo_delay.{png,fig}` | **PASS** | 720/720 OK in `607.1 s`, max bal err `0.000e+00`, 0 conflicts. `ICTMcity` wins **7/12**, `ICTM` wins **3/12**, **`SOTL` wins 2/12** (`medium_PlanA` 39.2, `fewer_turns_PlanA` 41.3 s) |
| 3C — MATLAB vs Octave cross-check (`medium`, Plan B, seed 201) | `sumo_matlab/run_sitra_twoway_planned_check.m` | `data/sitra_twoway_matlab_vs_octave.csv` | **PASS** | **Bit-for-bit match (`±0.000 s`)** on all 5 controllers (`Webster`, `Actuated`, `MaxPressure`, `ICTM`, `ICTMcity`) |
| 3D — Simscape `SITRA_Two_Way_S5.slx` | `sumo_matlab/build_SITRA_Two_Way_S5.m` | `models/SITRA_Two_Way_S5.slx`, `data/sitra_twoway_simscape_check.csv`, `figures/sitra_twoway_simscape.{png,fig}` | **PASS** | 16 × 1 F capacitors + matrix interlock: max `|vC - q_MATLAB| = 4.000 µV` (mean `0.091 µV`), 0 interlock violations |
| 4A — Peelamedu corridor (`scale=0.07`, seeds 11–13, 15 runs) | `sumo_matlab/run_coimbatore_bridge.m` (`sumo_bridge.py` + `sumo_run.m`) | `data/sumo_corridor_city_matlab.csv`, `data/sumo_corridor_city_summary.csv`, `figures/sumo_corridor_city.{png,fig}` | **PASS** | 15/15 OK in `361.5 s`, `bal=0`, `conf=0`. Means: `Fixed` 818.2 (v13: 804.4), `SumoActuated` 385.8 (v13: 385.8), `MaxPressure` 384.2 (v13: 389.0), `ICTM` 349.5, **`ICTMcity` 270.7 s** (tel 1.3, served 0.810; v13 no-police 360.3 s) |
| 4B — Coimbatore city (`scale=0.03`, seed 11, 5 runs, no 300 s limit) | `sumo_matlab/run_coimbatore_bridge.m` (`sumo_bridge.py` + `sumo_run.m`) | `data/sumo_corridor_city_matlab.csv`, `data/sumo_corridor_city_summary.csv` | **PASS** | 5/5 OK in `731.6 s`, `bal=0`, `conf=10` (from OSM netconvert programs). `Fixed` 632.1 (v13: 614.6), `SumoActuated` 408.9 (v13: 403.8), `MaxPressure` 455.3 (tel 235; v13: 553.4), `ICTM` 330.0 (tel 11), **`ICTMcity` 311.0 s** (tel 17; v13: 264.2 s) |
| 5 — RESCO 8 maps (seeds 1–5, 5 ctrls = 200 runs) | `sumo_matlab/run_resco.m`, `compare_resco_octave.py` | `data/resco_runs_matlab.csv`, `data/resco_matlab_vs_octave.csv`, `data/resco_summary_matlab.csv`, `figures/resco_matlab.{png,fig}` | **PASS** | 200/200 OK in `794 s` (`13m 14s`). **191/200 within 0.1 s** of `octave/resco_runs.csv` (**175/175 on `cologne3`–`arterial4x4`**). All 9 diffs strictly on `cologne1` (max `3.915 s` Fixed s2; verified Windows vs Linux SUMO 1.29 tie-breaking in pure Python `libsumo`). `ICTMcity` wins 4/8, `ICTM` wins 3/8, `MaxPressure` wins `cologne3` (20.7), `SumoActuated` wins `ingolstadt21` (79.9) |
| 6 — Power path DC48 vs AC230 + Eq. (7)/(8) + 24 elements | `build_Power_Path_DC48.m`, `run_power_path_comparison.m` | `models/Power_Path_DC48.slx`, `data/power_path_dc_vs_ac.csv`, `data/eq7_eq8_verification.csv`, `data/power_electronics_elements.csv`, `figures/power_path_dc_vs_ac.{png,fig}` | **PASS** | `AC230` bus 23.99 V (link ripple 6.36 V); `DC48` bus 24.01 V (link ripple 0.51 V). Eq. (7) 1-step delay diff `0.000e+00`; Eq. (7) duty `WARN` (0.3988 vs 0.5007) explained by `Ts_local = 20 µs` carrier quantization (5 points/cycle). Eq. (8) all 8 combos + OC + UV PASS |
| 6 — External references (8 URLs) | `sumo_matlab/fetch_references.py` | `data/reference_verification.{json,csv}` | **PASS (7/8)** | 7 verified verbatim; `IS_7537_Draft` HTTP 404 (not verified) |
| 7 — Isolated logic tests (13 rules) | `sumo_matlab/test_logic_rules.m` | `data/logic_rule_tests.csv` | **PASS** | 13/13 PASS |
| 8 — Diagrams & verification report | `make_clarity_diagrams.py`, `build_clarity_report.py` | `drawio/*.{drawio,png}`, `SITRA_Field_Count_Sheet.docx`, `Clarity_and_Verification.{docx,pdf}` | **PASS** | Indo-HCM row bug fixed (no longer "4.000 µV"); Eq. (7) explanation added; all old tables/figures replaced |

---

## Every case where `ICTM` or `ICTMcity` lost (honest summary)

1. **Two-way SITRA MATLAB queue (`201–210`, 13 cases):**
   - `SOTL` won `high_PlanB` (57.5 vs `ICTMcity` 60.7 / `ICTM` 64.2 s), `onesided_PlanB` (34.5 vs 37.9 / 36.7 s), and `surge_PlanB` (34.6 vs 35.3 / 35.8 s).
   - `ICTM` beat `ICTMcity` on `lamp_fault_PlanB` (38.6 vs 41.2 s) and `onesided_PlanB` (36.7 vs 37.9 s).
2. **Two-way SITRA live SUMO (`211–220`, 12 case×plan pairs):**
   - `SOTL` won `medium_PlanA` (39.2 vs `ICTMcity` 39.3 / `ICTM` 40.5 s) and `fewer_turns_PlanA` (41.3 vs 42.5 / 44.4 s).
   - `ICTM` beat `ICTMcity` on `low_PlanA` (27.4 vs 27.9), `surge_SW_PlanA` (53.6 vs 54.7), and `low_PlanB` (22.4 vs 22.6).
3. **RESCO 8 maps (median delay, seeds 1–5):**
   - `cologne3`: `MaxPressure` (20.7 s) beat `ICTMcity` (21.5 s) and `ICTM` (24.3 s).
   - `ingolstadt21`: `SumoActuated` (79.9 s) beat `ICTMcity` (96.1 s) and `ICTM` (101.2 s).
   - Note: `ICTM` beat `ICTMcity` on `cologne8` (19.9 vs 20.3), `grid4x4` (36.8 vs 38.6), and `arterial4x4` (666.9 vs 673.2).
4. **Peelamedu corridor (`scale=0.07`, seeds 11–13):**
   - On seed 11 alone, `ICTM` (435.9 s) lost to `SumoActuated` (367.4 s) and `MaxPressure` (433.5 s); `ICTMcity` (268.7 s) beat all others.
   - Across 3-seed means, `ICTMcity` (270.7 s) beat `ICTM` (349.5 s), `MaxPressure` (384.2 s), `SumoActuated` (385.8 s), and `Fixed` (818.2 s).
5. **Coimbatore city (`scale=0.03`, seed 11):**
   - Neither lost to `Fixed`, `SumoActuated`, or `MaxPressure` (`ICTMcity` 311.0 < `ICTM` 330.0 < `SumoActuated` 408.9 < `MaxPressure` 455.3 < `Fixed` 632.1 s), though stored Python v13 (with network-wide rules) was lower (264.2 s).

---

## Journal-paper edits needed later (`Report/ICTM_Tetris_Short_Paper/` NOT edited)

1. Clarify the original SITRA model is **one-way** with **assumed** capacities `[0.65, 0.35, 0.25, 0.45] veh/s`, demand, and storage `[60, 20]`.
2. Describe `mpcSignalModel.m` ("SITRA-MPC") accurately as a greedy 1 s green-split rule (unused horizon/weight fields).
3. Update `flow_framework.png` and `framework.drawio` so the 1-way SITRA SUMO test bed is separated from the 2-way corridor/city/RESCO beds, and note v13 differences.
4. Update `ictm_tetris_algorithm.drawio` with the 6 missing rules (150 s starving, platoon hold, exit relay, metering, special mode, police) using `Report/Clarity_and_Verification/drawio/ictm_tetris_full.drawio`.
5. Fix `C_damp / C_out` comment in `S5_physical_params.m` (`1.42×`, not `2–4×`), label Layer B values as placeholders, include the Eq. (7) carrier-quantization note (`0.3988` vs `0.5007`), and note `Power_Path_DC48.slx` works without mains AC.
6. Report RESCO **medians**, single-run gridlocks, and Windows-vs-Linux `cologne1` tie-breaking explicitly; do not mix `ictm_general.m` (exact queues, no network-wide rules) with stored v13.
7. State `run_stage7_sumo_resco.m` only re-plots stored JSON; cite `sumo_bridge.py` + `sumo_run.m` + `run_resco.m` + `run_coimbatore_bridge.m` instead.
8. State remaining assumptions: SH233 lane count (2), lane width (3.5 m), PCU/veh (0.975), assumed two-way demand/turning shares (`SITRA_Field_Count_Sheet.docx` provided), and `IS 7537` draft HTTP 404.
